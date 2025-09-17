import { useState, useRef, useCallback } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Slider } from '@/components/ui/slider.jsx'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select.jsx'
import { Progress } from '@/components/ui/progress.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { 
  Upload, 
  Play, 
  Pause, 
  Download, 
  Settings, 
  Image as ImageIcon,
  Video,
  Layers,
  Move,
  RotateCcw,
  Zap,
  CheckCircle,
  AlertCircle,
  Loader2
} from 'lucide-react'
import './App.css'

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [videoInfo, setVideoInfo] = useState(null)
  const [processing, setProcessing] = useState(false)
  const [processedVideo, setProcessedVideo] = useState(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [logoPosition, setLogoPosition] = useState('bottom-right')
  const [logoOpacity, setLogoOpacity] = useState([80])
  const [logoSize, setLogoSize] = useState([15])
  const [currentStep, setCurrentStep] = useState('upload') // upload, configure, processing, complete
  
  const fileInputRef = useRef(null)
  const videoPreviewRef = useRef(null)

  const handleFileSelect = useCallback((event) => {
    const file = event.target.files[0]
    if (file) {
      setSelectedFile(file)
      setCurrentStep('configure')
      
      // محاكاة الحصول على معلومات الفيديو
      const video = document.createElement('video')
      video.preload = 'metadata'
      video.onloadedmetadata = () => {
        setVideoInfo({
          duration: video.duration,
          width: video.videoWidth,
          height: video.videoHeight,
          size: file.size
        })
      }
      video.src = URL.createObjectURL(file)
    }
  }, [])

  const handleUpload = useCallback(async () => {
    if (!selectedFile) return

    setProcessing(true)
    setCurrentStep('processing')
    
    const formData = new FormData()
    formData.append('video', selectedFile)

    try {
      // محاكاة رفع الملف
      const uploadResponse = await fetch('/api/video/upload', {
        method: 'POST',
        body: formData
      })
      
      if (uploadResponse.ok) {
        const uploadResult = await uploadResponse.json()
        
        // معالجة الفيديو
        const processResponse = await fetch('/api/video/process', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            file_id: uploadResult.file_id,
            logo_position: logoPosition,
            logo_opacity: logoOpacity[0] / 100,
            logo_size_ratio: logoSize[0] / 100
          })
        })
        
        if (processResponse.ok) {
          const processResult = await processResponse.json()
          setProcessedVideo(processResult)
          setCurrentStep('complete')
        }
      }
    } catch (error) {
      console.error('خطأ في معالجة الفيديو:', error)
    } finally {
      setProcessing(false)
    }
  }, [selectedFile, logoPosition, logoOpacity, logoSize])

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const formatDuration = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="border-b border-slate-700 bg-slate-900/50 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <Video className="h-8 w-8 text-purple-400" />
                <h1 className="text-2xl font-bold text-white">AZURA WORLD</h1>
              </div>
              <Badge variant="secondary" className="bg-purple-500/20 text-purple-300">
                محرر الفيديو المتقدم
              </Badge>
            </div>
            <div className="flex items-center space-x-2">
              <Button variant="outline" size="sm" className="border-slate-600 text-slate-300">
                <Settings className="h-4 w-4 mr-2" />
                الإعدادات
              </Button>
            </div>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          
          {/* Sidebar - أدوات التحكم */}
          <div className="lg:col-span-1 space-y-6">
            
            {/* رفع الملف */}
            <Card className="bg-slate-800/50 border-slate-700">
              <CardHeader>
                <CardTitle className="text-white flex items-center">
                  <Upload className="h-5 w-5 mr-2 text-purple-400" />
                  رفع الفيديو
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="video/*"
                  onChange={handleFileSelect}
                  className="hidden"
                />
                <Button 
                  onClick={() => fileInputRef.current?.click()}
                  className="w-full bg-purple-600 hover:bg-purple-700"
                  disabled={processing}
                >
                  <Upload className="h-4 w-4 mr-2" />
                  اختيار فيديو
                </Button>
                
                {selectedFile && (
                  <div className="space-y-2">
                    <div className="text-sm text-slate-300">
                      <p className="font-medium">{selectedFile.name}</p>
                      <p className="text-slate-400">{formatFileSize(selectedFile.size)}</p>
                    </div>
                    {videoInfo && (
                      <div className="text-xs text-slate-400 space-y-1">
                        <p>المدة: {formatDuration(videoInfo.duration)}</p>
                        <p>الدقة: {videoInfo.width}x{videoInfo.height}</p>
                      </div>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* إعدادات اللوجو */}
            {currentStep !== 'upload' && (
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader>
                  <CardTitle className="text-white flex items-center">
                    <ImageIcon className="h-5 w-5 mr-2 text-purple-400" />
                    إعدادات اللوجو
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  
                  {/* موضع اللوجو */}
                  <div className="space-y-2">
                    <label className="text-sm font-medium text-slate-300">موضع اللوجو</label>
                    <Select value={logoPosition} onValueChange={setLogoPosition}>
                      <SelectTrigger className="bg-slate-700 border-slate-600 text-white">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent className="bg-slate-700 border-slate-600">
                        <SelectItem value="top-left">أعلى اليسار</SelectItem>
                        <SelectItem value="top-right">أعلى اليمين</SelectItem>
                        <SelectItem value="bottom-left">أسفل اليسار</SelectItem>
                        <SelectItem value="bottom-right">أسفل اليمين</SelectItem>
                        <SelectItem value="center">الوسط</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  {/* شفافية اللوجو */}
                  <div className="space-y-2">
                    <label className="text-sm font-medium text-slate-300">
                      الشفافية: {logoOpacity[0]}%
                    </label>
                    <Slider
                      value={logoOpacity}
                      onValueChange={setLogoOpacity}
                      max={100}
                      min={10}
                      step={5}
                      className="w-full"
                    />
                  </div>

                  {/* حجم اللوجو */}
                  <div className="space-y-2">
                    <label className="text-sm font-medium text-slate-300">
                      الحجم: {logoSize[0]}%
                    </label>
                    <Slider
                      value={logoSize}
                      onValueChange={setLogoSize}
                      max={30}
                      min={5}
                      step={1}
                      className="w-full"
                    />
                  </div>

                  {/* زر المعالجة */}
                  <Button 
                    onClick={handleUpload}
                    className="w-full bg-green-600 hover:bg-green-700"
                    disabled={!selectedFile || processing}
                  >
                    {processing ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        جاري المعالجة...
                      </>
                    ) : (
                      <>
                        <Zap className="h-4 w-4 mr-2" />
                        معالجة الفيديو
                      </>
                    )}
                  </Button>
                </CardContent>
              </Card>
            )}

            {/* حالة المعالجة */}
            {processing && (
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader>
                  <CardTitle className="text-white flex items-center">
                    <Loader2 className="h-5 w-5 mr-2 text-blue-400 animate-spin" />
                    حالة المعالجة
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <Progress value={uploadProgress} className="w-full" />
                    <p className="text-sm text-slate-300">
                      جاري معالجة الفيديو وإضافة اللوجو...
                    </p>
                  </div>
                </CardContent>
              </Card>
            )}

            {/* النتيجة النهائية */}
            {processedVideo && (
              <Card className="bg-slate-800/50 border-slate-700">
                <CardHeader>
                  <CardTitle className="text-white flex items-center">
                    <CheckCircle className="h-5 w-5 mr-2 text-green-400" />
                    تم بنجاح!
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <Button 
                    className="w-full bg-blue-600 hover:bg-blue-700"
                    onClick={() => window.open(processedVideo.download_url, '_blank')}
                  >
                    <Download className="h-4 w-4 mr-2" />
                    تحميل الفيديو
                  </Button>
                </CardContent>
              </Card>
            )}
          </div>

          {/* المنطقة الرئيسية - معاينة الفيديو */}
          <div className="lg:col-span-3">
            <Card className="bg-slate-800/50 border-slate-700 h-full">
              <CardHeader>
                <CardTitle className="text-white flex items-center justify-between">
                  <div className="flex items-center">
                    <Play className="h-5 w-5 mr-2 text-purple-400" />
                    معاينة الفيديو
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline" className="border-slate-600 text-slate-300">
                      {currentStep === 'upload' && 'اختر فيديو للبدء'}
                      {currentStep === 'configure' && 'جاهز للمعالجة'}
                      {currentStep === 'processing' && 'جاري المعالجة'}
                      {currentStep === 'complete' && 'تم الانتهاء'}
                    </Badge>
                  </div>
                </CardTitle>
              </CardHeader>
              <CardContent className="h-full">
                <div className="relative h-full min-h-[400px] bg-slate-900 rounded-lg border-2 border-dashed border-slate-600 flex items-center justify-center">
                  
                  {!selectedFile ? (
                    <div className="text-center space-y-4">
                      <Video className="h-16 w-16 text-slate-500 mx-auto" />
                      <div className="space-y-2">
                        <h3 className="text-xl font-semibold text-slate-300">
                          ابدأ بإضافة فيديو
                        </h3>
                        <p className="text-slate-400">
                          اختر ملف فيديو لبدء عملية إضافة اللوجو والمعالجة
                        </p>
                      </div>
                      <Button 
                        onClick={() => fileInputRef.current?.click()}
                        variant="outline"
                        className="border-purple-500 text-purple-400 hover:bg-purple-500/10"
                      >
                        <Upload className="h-4 w-4 mr-2" />
                        اختيار فيديو
                      </Button>
                    </div>
                  ) : (
                    <div className="w-full h-full flex items-center justify-center">
                      <video
                        ref={videoPreviewRef}
                        src={URL.createObjectURL(selectedFile)}
                        controls
                        className="max-w-full max-h-full rounded-lg shadow-lg"
                      />
                    </div>
                  )}

                  {/* مؤشر موضع اللوجو */}
                  {selectedFile && currentStep === 'configure' && (
                    <div className="absolute inset-4 pointer-events-none">
                      <div 
                        className={`absolute w-16 h-8 bg-purple-500/30 border-2 border-purple-400 rounded flex items-center justify-center text-xs text-white font-bold ${
                          logoPosition === 'top-left' ? 'top-0 left-0' :
                          logoPosition === 'top-right' ? 'top-0 right-0' :
                          logoPosition === 'bottom-left' ? 'bottom-0 left-0' :
                          logoPosition === 'bottom-right' ? 'bottom-0 right-0' :
                          'top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2'
                        }`}
                        style={{ opacity: logoOpacity[0] / 100 }}
                      >
                        LOGO
                      </div>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App

