import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { Progress } from '@/components/ui/progress';
import { ArrowLeft, ArrowRight, Camera, Check, Upload } from 'lucide-react';
import { useCamera } from '@/hooks/useCamera';
import { studentsAPI } from '@/lib/api';
import { toast } from 'sonner';
import { cn } from '@/lib/utils';

type Step = 'info' | 'consent' | 'photos';

const AddStudent = () => {
  const navigate = useNavigate();
  const [currentStep, setCurrentStep] = useState<Step>('info');
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Step 1: Student Info
  const [formData, setFormData] = useState({
    roll_number: '',
    name: '',
    email: '',
    department: '',
    year: '',
  });

  // Step 2: Consent
  const [consentAccepted, setConsentAccepted] = useState(false);

  // Step 3: Photos
  const [capturedPhotos, setCapturedPhotos] = useState<string[]>([]);
  const { videoRef, canvasRef, isStreaming, error, startCamera, stopCamera, capturePhoto, compressImage } = useCamera();

  const steps = [
    { id: 'info', label: 'Student Info', icon: '1' },
    { id: 'consent', label: 'Consent', icon: '2' },
    { id: 'photos', label: 'Photos', icon: '3' },
  ];

  const currentStepIndex = steps.findIndex((s) => s.id === currentStep);
  const progress = ((currentStepIndex + 1) / steps.length) * 100;

  const handleNext = () => {
    if (currentStep === 'info') {
      if (!formData.roll_number || !formData.name || !formData.email || !formData.department || !formData.year) {
        toast.error('Please fill in all required fields');
        return;
      }
      setCurrentStep('consent');
    } else if (currentStep === 'consent') {
      if (!consentAccepted) {
        toast.error('Please accept the consent form to proceed');
        return;
      }
      setCurrentStep('photos');
      setTimeout(() => startCamera(), 100);
    }
  };

  const handleBack = () => {
    if (currentStep === 'consent') {
      setCurrentStep('info');
    } else if (currentStep === 'photos') {
      stopCamera();
      setCurrentStep('consent');
    }
  };

  const handleCapturePhoto = async () => {
    const photo = await capturePhoto();
    if (photo) {
      const compressed = await compressImage(photo, 200);
      setCapturedPhotos((prev) => [...prev, compressed]);
      toast.success(`Photo ${capturedPhotos.length + 1} captured`);
    }
  };

  const handleSubmit = async () => {
    if (capturedPhotos.length < 3) {
      toast.error('Please capture at least 3 photos');
      return;
    }

    setIsSubmitting(true);
    try {
      const formDataToSend = new FormData();

      // Add metadata as JSON
      const metadata = {
        roll_number: formData.roll_number,
        name: formData.name,
        email: formData.email,
        department: formData.department,
        year: parseInt(formData.year),
        consent: {
          date: new Date().toISOString(),
          version: '1.0',
        },
      };
      formDataToSend.append('metadata', JSON.stringify(metadata));

      // Add photos
      capturedPhotos.forEach((photo, index) => {
        const blob = dataURLtoBlob(photo);
        formDataToSend.append('photos', blob, `photo${index + 1}.jpg`);
      });

      await studentsAPI.create(formDataToSend);
      toast.success('Student added successfully!');
      stopCamera();
      navigate('/students');
    } catch (error: any) {
      console.error('Failed to add student:', error);
      toast.error(error.response?.data?.message || 'Failed to add student');
    } finally {
      setIsSubmitting(false);
    }
  };

  const dataURLtoBlob = (dataUrl: string): Blob => {
    const arr = dataUrl.split(',');
    const mime = arr[0].match(/:(.*?);/)?.[1] || 'image/jpeg';
    const bstr = atob(arr[1]);
    let n = bstr.length;
    const u8arr = new Uint8Array(n);
    while (n--) {
      u8arr[n] = bstr.charCodeAt(n);
    }
    return new Blob([u8arr], { type: mime });
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" onClick={() => navigate('/students')}>
          <ArrowLeft className="h-5 w-5" />
        </Button>
        <div>
          <h1 className="text-3xl font-bold">Add New Student</h1>
          <p className="text-muted-foreground">Complete the 3-step enrollment process</p>
        </div>
      </div>

      {/* Progress Bar */}
      <Card>
        <CardContent className="pt-6">
          <div className="mb-4 flex justify-between">
            {steps.map((step, index) => (
              <div key={step.id} className="flex flex-col items-center">
                <div
                  className={cn(
                    'mb-2 flex h-10 w-10 items-center justify-center rounded-full text-sm font-semibold',
                    index <= currentStepIndex
                      ? 'bg-primary text-primary-foreground'
                      : 'bg-muted text-muted-foreground'
                  )}
                >
                  {index < currentStepIndex ? <Check className="h-5 w-5" /> : step.icon}
                </div>
                <span className="text-xs font-medium">{step.label}</span>
              </div>
            ))}
          </div>
          <Progress value={progress} className="h-2" />
        </CardContent>
      </Card>

      {/* Step Content */}
      {currentStep === 'info' && (
        <Card>
          <CardHeader>
            <CardTitle>Student Information</CardTitle>
            <CardDescription>Enter the student's basic details</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="roll_number">Roll Number *</Label>
                <Input
                  id="roll_number"
                  placeholder="2024001"
                  value={formData.roll_number}
                  onChange={(e) => setFormData({ ...formData, roll_number: e.target.value })}
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="name">Full Name *</Label>
                <Input
                  id="name"
                  placeholder="John Doe"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  required
                />
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="email">Email *</Label>
              <Input
                id="email"
                type="email"
                placeholder="student@university.edu"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                required
              />
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="department">Department *</Label>
                <Select value={formData.department} onValueChange={(value) => setFormData({ ...formData, department: value })}>
                  <SelectTrigger id="department">
                    <SelectValue placeholder="Select department" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Computer Science">Computer Science</SelectItem>
                    <SelectItem value="Electrical">Electrical</SelectItem>
                    <SelectItem value="Mechanical">Mechanical</SelectItem>
                    <SelectItem value="Civil">Civil</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-2">
                <Label htmlFor="year">Year *</Label>
                <Select value={formData.year} onValueChange={(value) => setFormData({ ...formData, year: value })}>
                  <SelectTrigger id="year">
                    <SelectValue placeholder="Select year" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="1">Year 1</SelectItem>
                    <SelectItem value="2">Year 2</SelectItem>
                    <SelectItem value="3">Year 3</SelectItem>
                    <SelectItem value="4">Year 4</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <div className="flex justify-end">
              <Button onClick={handleNext}>
                Next
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {currentStep === 'consent' && (
        <Card>
          <CardHeader>
            <CardTitle>Consent Form</CardTitle>
            <CardDescription>Please read and accept the biometric data consent</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="rounded-lg border bg-muted/50 p-4 text-sm space-y-2">
              <h3 className="font-semibold">Biometric Data Collection Consent</h3>
              <p>
                I hereby consent to the collection and processing of my facial biometric data for the
                purpose of attendance tracking. I understand that:
              </p>
              <ul className="list-disc space-y-1 pl-6">
                <li>My facial images will be stored securely and used only for attendance purposes</li>
                <li>The data will be protected in accordance with privacy regulations</li>
                <li>I can request deletion of my data at any time</li>
                <li>The system uses encrypted storage and secure processing</li>
              </ul>
              <p className="mt-4 text-xs text-muted-foreground">
                Version 1.0 | Last updated: {new Date().toLocaleDateString()}
              </p>
            </div>
            <div className="flex items-start space-x-2">
              <Checkbox
                id="consent"
                checked={consentAccepted}
                onCheckedChange={(checked) => setConsentAccepted(checked as boolean)}
              />
              <label htmlFor="consent" className="text-sm leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70">
                I have read and accept the biometric data collection consent form
              </label>
            </div>
            <div className="flex justify-between">
              <Button variant="outline" onClick={handleBack}>
                <ArrowLeft className="mr-2 h-4 w-4" />
                Back
              </Button>
              <Button onClick={handleNext} disabled={!consentAccepted}>
                Next
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {currentStep === 'photos' && (
        <Card>
          <CardHeader>
            <CardTitle>Photo Capture</CardTitle>
            <CardDescription>
              Capture 5 photos from different angles for best recognition (minimum 3 required)
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="relative aspect-video overflow-hidden rounded-lg bg-black">
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className="h-full w-full object-cover"
              />
              <canvas ref={canvasRef} className="hidden" />
              {error && (
                <div className="absolute inset-0 flex items-center justify-center bg-black/80 p-4 text-center text-sm text-white">
                  {error}
                </div>
              )}
            </div>

            <div className="flex items-center justify-between">
              <p className="text-sm text-muted-foreground">
                Photos captured: {capturedPhotos.length} / 5
              </p>
              <Button
                onClick={handleCapturePhoto}
                disabled={!isStreaming || capturedPhotos.length >= 5}
              >
                <Camera className="mr-2 h-4 w-4" />
                Capture Photo
              </Button>
            </div>

            {capturedPhotos.length > 0 && (
              <div className="grid grid-cols-5 gap-2">
                {capturedPhotos.map((photo, index) => (
                  <div key={index} className="relative aspect-square overflow-hidden rounded-lg border">
                    <img src={photo} alt={`Capture ${index + 1}`} className="h-full w-full object-cover" />
                  </div>
                ))}
              </div>
            )}

            <div className="flex justify-between">
              <Button variant="outline" onClick={handleBack}>
                <ArrowLeft className="mr-2 h-4 w-4" />
                Back
              </Button>
              <Button
                onClick={handleSubmit}
                disabled={capturedPhotos.length < 3 || isSubmitting}
                className="bg-success hover:bg-success/90"
              >
                {isSubmitting ? (
                  'Submitting...'
                ) : (
                  <>
                    <Upload className="mr-2 h-4 w-4" />
                    Submit
                  </>
                )}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default AddStudent;
