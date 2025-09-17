from flask import Blueprint, request, jsonify, current_app, send_file
from werkzeug.utils import secure_filename
import os
import uuid
import cv2
import numpy as np
from moviepy import VideoFileClip, ImageClip, CompositeVideoClip
from PIL import Image
import tempfile
import shutil
from datetime import datetime
import json
from src.services.s3_service import s3_service

video_bp = Blueprint('video', __name__)

# إعدادات الفيديو
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'

def allowed_file(filename):
    """فحص امتداد الملف المسموح"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def ensure_directories():
    """إنشاء المجلدات المطلوبة"""
    for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER]:
        if not os.path.exists(folder):
            os.makedirs(folder)

def get_video_info(video_path):
    """الحصول على معلومات الفيديو"""
    try:
        clip = VideoFileClip(video_path)
        info = {
            'duration': clip.duration,
            'fps': clip.fps,
            'size': clip.size,
            'width': clip.w,
            'height': clip.h
        }
        clip.close()
        return info
    except Exception as e:
        return None

def calculate_logo_position(video_width, video_height, logo_width, logo_height, position='bottom-right', margin=20):
    """حساب موضع اللوجو بناءً على دقة الفيديو"""
    positions = {
        'top-left': (margin, margin),
        'top-right': (video_width - logo_width - margin, margin),
        'bottom-left': (margin, video_height - logo_height - margin),
        'bottom-right': (video_width - logo_width - margin, video_height - logo_height - margin),
        'center': ((video_width - logo_width) // 2, (video_height - logo_height) // 2)
    }
    return positions.get(position, positions['bottom-right'])

def resize_logo(logo_path, target_width=None, target_height=None, max_size_ratio=0.15):
    """تغيير حجم اللوجو بناءً على دقة الفيديو"""
    try:
        with Image.open(logo_path) as img:
            original_width, original_height = img.size
            
            if target_width and target_height:
                # حساب الحد الأقصى للحجم بناءً على نسبة من الفيديو
                max_width = int(target_width * max_size_ratio)
                max_height = int(target_height * max_size_ratio)
                
                # الحفاظ على نسبة العرض إلى الارتفاع
                ratio = min(max_width / original_width, max_height / original_height)
                new_width = int(original_width * ratio)
                new_height = int(original_height * ratio)
                
                resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # حفظ الصورة المعدلة
                temp_path = tempfile.mktemp(suffix='.png')
                resized_img.save(temp_path, 'PNG')
                return temp_path, new_width, new_height
            
        return logo_path, original_width, original_height
    except Exception as e:
        print(f"خطأ في تغيير حجم اللوجو: {e}")
        return None, None, None

def add_logo_to_video(video_path, logo_path, output_path, position='bottom-right', opacity=0.8, logo_size_ratio=0.15):
    """إضافة اللوجو إلى الفيديو"""
    try:
        # تحميل الفيديو
        video = VideoFileClip(video_path)
        
        # تغيير حجم اللوجو
        resized_logo_path, logo_width, logo_height = resize_logo(
            logo_path, 
            video.w, 
            video.h, 
            logo_size_ratio
        )
        
        if not resized_logo_path:
            raise Exception("فشل في تغيير حجم اللوجو")
        
        # حساب موضع اللوجو
        x, y = calculate_logo_position(video.w, video.h, logo_width, logo_height, position)
        
        # إنشاء كليب اللوجو
        logo = (ImageClip(resized_logo_path, transparent=True)
                .set_duration(video.duration)
                .set_position((x, y))
                .set_opacity(opacity))
        
        # دمج الفيديو مع اللوجو
        final_video = CompositeVideoClip([video, logo])
        
        # تصدير الفيديو النهائي
        final_video.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            fps=video.fps
        )
        
        # تنظيف الذاكرة
        video.close()
        logo.close()
        final_video.close()
        
        # حذف الملف المؤقت للوجو
        if resized_logo_path != logo_path:
            os.remove(resized_logo_path)
        
        return True
        
    except Exception as e:
        print(f"خطأ في إضافة اللوجو: {e}")
        return False

@video_bp.route('/upload', methods=['POST'])
def upload_video():
    """رفع الفيديو"""
    try:
        ensure_directories()
        
        if 'video' not in request.files:
            return jsonify({'error': 'لم يتم العثور على ملف الفيديو'}), 400
        
        file = request.files['video']
        if file.filename == '':
            return jsonify({'error': 'لم يتم اختيار ملف'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'نوع الملف غير مدعوم'}), 400
        
        # إنشاء اسم ملف فريد
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        
        # حفظ الملف
        file.save(file_path)
        
        # الحصول على معلومات الفيديو
        video_info = get_video_info(file_path)
        if not video_info:
            os.remove(file_path)
            return jsonify({'error': 'فشل في قراءة معلومات الفيديو'}), 400
        
        return jsonify({
            'success': True,
            'file_id': unique_filename.split('.')[0],
            'filename': unique_filename,
            'video_info': video_info
        })
        
    except Exception as e:
        return jsonify({'error': f'خطأ في رفع الملف: {str(e)}'}), 500

@video_bp.route('/process', methods=['POST'])
def process_video():
    """معالجة الفيديو وإضافة اللوجو"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'لم يتم إرسال بيانات'}), 400
        
        file_id = data.get('file_id')
        logo_position = data.get('logo_position', 'bottom-right')
        logo_opacity = float(data.get('logo_opacity', 0.8))
        logo_size_ratio = float(data.get('logo_size_ratio', 0.15))
        
        if not file_id:
            return jsonify({'error': 'معرف الملف مطلوب'}), 400
        
        # البحث عن ملف الفيديو
        video_files = [f for f in os.listdir(UPLOAD_FOLDER) if f.startswith(file_id)]
        if not video_files:
            return jsonify({'error': 'لم يتم العثور على الفيديو'}), 404
        
        video_filename = video_files[0]
        video_path = os.path.join(UPLOAD_FOLDER, video_filename)
        
        # مسار اللوجو الافتراضي (يجب أن يكون موجود)
        logo_path = os.path.join('assets', 'logo.png')
        if not os.path.exists(logo_path):
            return jsonify({'error': 'ملف اللوجو غير موجود'}), 404
        
        # إنشاء اسم ملف الإخراج
        output_filename = f"processed_{file_id}.mp4"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        # معالجة الفيديو
        success = add_logo_to_video(
            video_path, 
            logo_path, 
            output_path, 
            logo_position, 
            logo_opacity, 
            logo_size_ratio
        )
        
        if success:
            # رفع الفيديو المعالج إلى S3
            s3_result = s3_service.upload_file(
                output_path,
                f"processed-videos/{file_id}.mp4",
                "video/mp4"
            )
            
            if s3_result['success']:
                # حذف الملفات المحلية بعد الرفع
                try:
                    os.remove(video_path)
                    os.remove(output_path)
                except:
                    pass
                
                return jsonify({
                    'success': True,
                    'output_file': output_filename,
                    'download_url': s3_result['public_url'],
                    's3_key': s3_result['object_key'],
                    'bucket': s3_result['bucket'],
                    'message': 'تم معالجة الفيديو ورفعه إلى S3 بنجاح'
                })
            else:
                # في حالة فشل الرفع، إرجاع الرابط المحلي
                return jsonify({
                    'success': True,
                    'output_file': output_filename,
                    'download_url': f'/api/video/download/{output_filename}',
                    'message': 'تم معالجة الفيديو بنجاح (محلياً)',
                    's3_error': s3_result.get('error')
                })
        else:
            return jsonify({'error': 'فشل في معالجة الفيديو'}), 500
            
    except Exception as e:
        return jsonify({'error': f'خطأ في معالجة الفيديو: {str(e)}'}), 500

@video_bp.route('/download/<filename>')
def download_video(filename):
    """تحميل الفيديو المعالج"""
    try:
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        if not os.path.exists(file_path):
            return jsonify({'error': 'الملف غير موجود'}), 404
        
        return send_file(file_path, as_attachment=True)
        
    except Exception as e:
        return jsonify({'error': f'خطأ في تحميل الملف: {str(e)}'}), 500

@video_bp.route('/status/<file_id>')
def get_status(file_id):
    """الحصول على حالة معالجة الفيديو"""
    try:
        # فحص وجود الملف الأصلي
        video_files = [f for f in os.listdir(UPLOAD_FOLDER) if f.startswith(file_id)]
        if not video_files:
            return jsonify({'status': 'not_found'})
        
        # فحص وجود الملف المعالج
        output_filename = f"processed_{file_id}.mp4"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        if os.path.exists(output_path):
            return jsonify({
                'status': 'completed',
                'output_file': output_filename,
                'download_url': f'/api/video/download/{output_filename}'
            })
        else:
            return jsonify({'status': 'pending'})
            
    except Exception as e:
        return jsonify({'error': f'خطأ في الحصول على الحالة: {str(e)}'}), 500

@video_bp.route('/settings', methods=['GET', 'POST'])
def video_settings():
    """إعدادات معالجة الفيديو"""
    if request.method == 'GET':
        return jsonify({
            'logo_positions': ['top-left', 'top-right', 'bottom-left', 'bottom-right', 'center'],
            'max_file_size': MAX_FILE_SIZE,
            'allowed_extensions': list(ALLOWED_EXTENSIONS),
            'default_opacity': 0.8,
            'default_size_ratio': 0.15
        })
    
    # يمكن إضافة منطق لتحديث الإعدادات هنا
    return jsonify({'success': True})

