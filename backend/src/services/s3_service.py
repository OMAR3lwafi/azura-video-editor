import os
import uuid
import tempfile
from datetime import datetime, timedelta
import subprocess
import json

class S3Service:
    """خدمة تكامل AWS S3 باستخدام MCP"""
    
    def __init__(self):
        self.bucket_name = None
        self.region = None
        self._initialize_s3()
    
    def _initialize_s3(self):
        """تهيئة خدمة S3"""
        try:
            # الحصول على قائمة البكتات المتاحة
            result = subprocess.run([
                'manus-mcp-cli', 'tool', 'call', 'list-buckets', 
                '--server', 's3', '--input', '{}'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                buckets_data = json.loads(result.stdout)
                if buckets_data.get('buckets'):
                    # استخدام أول بكت متاح
                    self.bucket_name = buckets_data['buckets'][0]['name']
                    print(f"تم تهيئة S3 مع البكت: {self.bucket_name}")
                else:
                    print("لم يتم العثور على بكتات S3")
            else:
                print(f"خطأ في تهيئة S3: {result.stderr}")
                
        except Exception as e:
            print(f"خطأ في تهيئة خدمة S3: {e}")
    
    def upload_file(self, file_path, object_key=None, content_type=None):
        """رفع ملف إلى S3"""
        try:
            if not self.bucket_name:
                raise Exception("لم يتم تهيئة S3 بشكل صحيح")
            
            if not object_key:
                # إنشاء مفتاح فريد للملف
                file_extension = os.path.splitext(file_path)[1]
                object_key = f"videos/{uuid.uuid4()}{file_extension}"
            
            # تحديد نوع المحتوى
            if not content_type:
                if file_path.endswith('.mp4'):
                    content_type = 'video/mp4'
                elif file_path.endswith('.png'):
                    content_type = 'image/png'
                elif file_path.endswith('.jpg') or file_path.endswith('.jpeg'):
                    content_type = 'image/jpeg'
                else:
                    content_type = 'application/octet-stream'
            
            # رفع الملف باستخدام MCP
            upload_params = {
                "bucket": self.bucket_name,
                "key": object_key,
                "file_path": file_path,
                "content_type": content_type
            }
            
            result = subprocess.run([
                'manus-mcp-cli', 'tool', 'call', 'upload-file',
                '--server', 's3', '--input', json.dumps(upload_params)
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                upload_result = json.loads(result.stdout)
                
                # إنشاء URL عام للملف
                public_url = self.generate_presigned_url(object_key)
                
                return {
                    'success': True,
                    'object_key': object_key,
                    'bucket': self.bucket_name,
                    'public_url': public_url,
                    'size': os.path.getsize(file_path)
                }
            else:
                raise Exception(f"فشل في رفع الملف: {result.stderr}")
                
        except Exception as e:
            print(f"خطأ في رفع الملف إلى S3: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_presigned_url(self, object_key, expiration=3600):
        """إنشاء URL مؤقت للوصول للملف"""
        try:
            if not self.bucket_name:
                raise Exception("لم يتم تهيئة S3 بشكل صحيح")
            
            # إنشاء URL مؤقت باستخدام MCP
            url_params = {
                "bucket": self.bucket_name,
                "key": object_key,
                "expiration": expiration
            }
            
            result = subprocess.run([
                'manus-mcp-cli', 'tool', 'call', 'generate-presigned-url',
                '--server', 's3', '--input', json.dumps(url_params)
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                url_result = json.loads(result.stdout)
                return url_result.get('url')
            else:
                # في حالة عدم توفر الخدمة، إنشاء URL بسيط
                return f"https://{self.bucket_name}.s3.amazonaws.com/{object_key}"
                
        except Exception as e:
            print(f"خطأ في إنشاء URL مؤقت: {e}")
            # إرجاع URL بسيط كبديل
            return f"https://{self.bucket_name}.s3.amazonaws.com/{object_key}"
    
    def delete_file(self, object_key):
        """حذف ملف من S3"""
        try:
            if not self.bucket_name:
                raise Exception("لم يتم تهيئة S3 بشكل صحيح")
            
            delete_params = {
                "bucket": self.bucket_name,
                "key": object_key
            }
            
            result = subprocess.run([
                'manus-mcp-cli', 'tool', 'call', 'delete-object',
                '--server', 's3', '--input', json.dumps(delete_params)
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                return {'success': True}
            else:
                raise Exception(f"فشل في حذف الملف: {result.stderr}")
                
        except Exception as e:
            print(f"خطأ في حذف الملف من S3: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_files(self, prefix=""):
        """عرض قائمة الملفات في S3"""
        try:
            if not self.bucket_name:
                raise Exception("لم يتم تهيئة S3 بشكل صحيح")
            
            list_params = {
                "bucket": self.bucket_name,
                "prefix": prefix
            }
            
            result = subprocess.run([
                'manus-mcp-cli', 'tool', 'call', 'list-objects',
                '--server', 's3', '--input', json.dumps(list_params)
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                list_result = json.loads(result.stdout)
                return {
                    'success': True,
                    'files': list_result.get('objects', [])
                }
            else:
                raise Exception(f"فشل في عرض الملفات: {result.stderr}")
                
        except Exception as e:
            print(f"خطأ في عرض ملفات S3: {e}")
            return {
                'success': False,
                'error': str(e)
            }

# إنشاء مثيل عام للخدمة
s3_service = S3Service()

