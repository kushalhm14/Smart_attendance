import { useState, useEffect, useRef } from 'react';
import { useCamera } from '@/hooks/useCamera';
import { attendanceAPI, sessionsAPI } from '@/lib/api';
import type { Session, AttendanceMarkResponse } from '@/types';
import { Button } from '@/components/ui/button';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { X, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { cn } from '@/lib/utils';
import { toast } from 'sonner';

const Kiosk = () => {
  const [fullscreen, setFullscreen] = useState(false);
  const [selectedSession, setSelectedSession] = useState<string>('');
  const [sessions, setSessions] = useState<Session[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [lastResult, setLastResult] = useState<AttendanceMarkResponse | null>(null);
  const [deviceId] = useState(() => `kiosk-${Date.now()}`);
  const containerRef = useRef<HTMLDivElement>(null);
  const processingIntervalRef = useRef<NodeJS.Timeout | null>(null);

  const { videoRef, canvasRef, isStreaming, error, startCamera, stopCamera, capturePhoto, compressImage } = useCamera();

  useEffect(() => {
    loadSessions();
  }, []);

  useEffect(() => {
    if (fullscreen && selectedSession && isStreaming) {
      // Start continuous detection
      processingIntervalRef.current = setInterval(() => {
        processFrame();
      }, 2000); // Process every 2 seconds
    } else {
      // Stop continuous detection
      if (processingIntervalRef.current) {
        clearInterval(processingIntervalRef.current);
        processingIntervalRef.current = null;
      }
    }

    return () => {
      if (processingIntervalRef.current) {
        clearInterval(processingIntervalRef.current);
      }
    };
  }, [fullscreen, selectedSession, isStreaming]);

  const loadSessions = async () => {
    try {
      const data = await sessionsAPI.getAll({ status: 'active' });
      setSessions(data);
      if (data.length > 0) {
        setSelectedSession(data[0].id);
      }
    } catch (error) {
      console.error('Failed to load sessions:', error);
      // Mock data for demo
      const mockSessions: Session[] = [
        {
          id: 'session-1',
          class_name: 'CS101 - Section A',
          subject: 'Data Structures',
          start_time: new Date().toISOString(),
          end_time: new Date(Date.now() + 2 * 60 * 60 * 1000).toISOString(),
          auto_close: true,
          status: 'active',
          created_by: 'prof-1',
          created_at: new Date().toISOString(),
        },
      ];
      setSessions(mockSessions);
      setSelectedSession(mockSessions[0].id);
    }
  };

  const processFrame = async () => {
    if (isProcessing || !selectedSession) return;

    setIsProcessing(true);
    try {
      const photo = await capturePhoto();
      if (!photo) return;

      const compressed = await compressImage(photo, 100);

      const response = await attendanceAPI.mark({
        session_id: selectedSession,
        image: compressed,
        device_id: deviceId,
      });

      setLastResult(response);

      // Show feedback
      if (response.status === 'present') {
        toast.success(`Welcome, ${response.student?.name}!`, {
          description: `Attendance marked at ${new Date(response.timestamp).toLocaleTimeString()}`,
        });
      } else if (response.status === 'duplicate') {
        toast.info('Already marked', {
          description: response.message,
        });
      } else if (response.status === 'low_confidence') {
        toast.warning('Low confidence', {
          description: 'Please position your face clearly',
        });
      }

      // Clear result after 5 seconds
      setTimeout(() => setLastResult(null), 5000);
    } catch (error: any) {
      console.error('Attendance marking failed:', error);
      if (error.response?.status !== 404) {
        toast.error('Recognition failed', {
          description: 'Please try again',
        });
      }
    } finally {
      setIsProcessing(false);
    }
  };

  const enterFullscreen = async () => {
    if (containerRef.current) {
      try {
        await containerRef.current.requestFullscreen();
        setFullscreen(true);
        await startCamera();
      } catch (error) {
        console.error('Fullscreen error:', error);
      }
    }
  };

  const exitFullscreen = () => {
    if (document.fullscreenElement) {
      document.exitFullscreen();
    }
    setFullscreen(false);
    stopCamera();
  };

  useEffect(() => {
    const handleFullscreenChange = () => {
      if (!document.fullscreenElement) {
        setFullscreen(false);
        stopCamera();
      }
    };

    document.addEventListener('fullscreenchange', handleFullscreenChange);
    return () => document.removeEventListener('fullscreenchange', handleFullscreenChange);
  }, []);

  return (
    <div ref={containerRef} className={cn(fullscreen ? 'fixed inset-0 z-50 bg-black' : 'space-y-6')}>
      {!fullscreen ? (
        <>
          <div>
            <h1 className="text-3xl font-bold">Attendance Kiosk</h1>
            <p className="text-muted-foreground">Full-screen biometric attendance marking</p>
          </div>

          <div className="mx-auto max-w-2xl space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Select Active Session</label>
              <Select value={selectedSession} onValueChange={setSelectedSession}>
                <SelectTrigger>
                  <SelectValue placeholder="Select a session" />
                </SelectTrigger>
                <SelectContent>
                  {sessions.map((session) => (
                    <SelectItem key={session.id} value={session.id}>
                      {session.class_name} - {session.subject}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <Button
              onClick={enterFullscreen}
              disabled={!selectedSession}
              size="lg"
              className="w-full bg-gradient-to-r from-primary to-primary-dark text-lg"
            >
              Start Kiosk Mode
            </Button>

            <div className="rounded-lg border bg-muted/50 p-4 text-sm space-y-2">
              <h3 className="font-semibold">Instructions:</h3>
              <ul className="list-disc space-y-1 pl-5">
                <li>Select an active session before starting</li>
                <li>The system will automatically detect faces</li>
                <li>Position your face clearly in front of the camera</li>
                <li>Wait for the green confirmation</li>
                <li>Press ESC to exit fullscreen mode</li>
              </ul>
            </div>
          </div>
        </>
      ) : (
        <div className="flex h-full flex-col">
          {/* Header */}
          <div className="flex items-center justify-between border-b border-white/10 bg-black/50 px-6 py-4 backdrop-blur">
            <h2 className="text-2xl font-bold text-white">
              {sessions.find((s) => s.id === selectedSession)?.class_name || 'Attendance Kiosk'}
            </h2>
            <Button variant="ghost" size="icon" onClick={exitFullscreen} className="text-white hover:bg-white/10">
              <X className="h-6 w-6" />
            </Button>
          </div>

          {/* Camera View */}
          <div className="relative flex-1">
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="h-full w-full object-cover"
            />
            <canvas ref={canvasRef} className="hidden" />

            {/* Status Overlay */}
            {lastResult && (
              <div className="absolute inset-x-0 top-0 flex justify-center p-8">
                <div
                  className={cn(
                    'flex items-center gap-4 rounded-2xl px-8 py-6 shadow-2xl backdrop-blur-xl',
                    lastResult.status === 'present'
                      ? 'bg-success/90 text-success-foreground'
                      : lastResult.status === 'duplicate'
                      ? 'bg-primary/90 text-primary-foreground'
                      : 'bg-warning/90 text-warning-foreground'
                  )}
                >
                  {lastResult.status === 'present' ? (
                    <CheckCircle2 className="h-12 w-12" />
                  ) : (
                    <AlertCircle className="h-12 w-12" />
                  )}
                  <div>
                    <p className="text-3xl font-bold">{lastResult.student?.name || 'Unknown'}</p>
                    {lastResult.student && (
                      <p className="text-xl opacity-90">{lastResult.student.roll_number}</p>
                    )}
                    <p className="text-lg opacity-75">
                      {lastResult.status === 'present'
                        ? 'Attendance Marked'
                        : lastResult.status === 'duplicate'
                        ? 'Already Marked'
                        : 'Low Confidence'}
                    </p>
                    <p className="text-sm opacity-60">
                      Confidence: {Math.round(lastResult.confidence * 100)}%
                    </p>
                  </div>
                </div>
              </div>
            )}

            {/* Processing Indicator */}
            {isProcessing && !lastResult && (
              <div className="absolute inset-x-0 bottom-0 flex justify-center p-8">
                <div className="flex items-center gap-3 rounded-2xl bg-black/80 px-6 py-4 text-white backdrop-blur">
                  <Loader2 className="h-6 w-6 animate-spin" />
                  <span className="text-lg">Processing...</span>
                </div>
              </div>
            )}

            {/* Error Message */}
            {error && (
              <div className="absolute inset-0 flex items-center justify-center bg-black/90 p-8 text-center">
                <div className="space-y-4">
                  <AlertCircle className="mx-auto h-16 w-16 text-destructive" />
                  <p className="text-2xl font-semibold text-white">{error}</p>
                  <Button onClick={startCamera} variant="secondary" size="lg">
                    Retry
                  </Button>
                </div>
              </div>
            )}
          </div>

          {/* Instructions */}
          <div className="border-t border-white/10 bg-black/50 px-6 py-4 text-center backdrop-blur">
            <p className="text-lg text-white/90">
              Position your face in front of the camera for automatic attendance marking
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default Kiosk;
