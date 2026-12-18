
import { useEffect, useRef, useState } from "react";
import {
  Image as ImageIcon,
  Video,
  Film,
  Upload,
  Sparkles,
  Download,
  Loader2,
  CheckCircle2,
  AlertCircle,
  X,
  Plus,
  WandSparkles,
  Clapperboard,
  MonitorPlay,
  Zap,
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

type Mode = "photo" | "video" | "reel";

type Job = {
  status?: string;
  progress?: number;
  message?: string;
  error?: string;
};

export default function App() {
  const [mode, setMode] = useState<Mode>("photo");
  const [image, setImage] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState("");
  const [imageResult, setImageResult] = useState("");
  const [video, setVideo] = useState<File | null>(null);
  const [videoPreview, setVideoPreview] = useState("");
  const [videoResult, setVideoResult] = useState("");
  const [clips, setClips] = useState<File[]>([]);
  const [busy, setBusy] = useState(false);
  const [progress, setProgress] = useState(0);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const imageInput = useRef<HTMLInputElement>(null);
  const videoInput = useRef<HTMLInputElement>(null);
  const reelInput = useRef<HTMLInputElement>(null);

  useEffect(() => {
    return () => {
      if (imagePreview) URL.revokeObjectURL(imagePreview);
      if (videoPreview) URL.revokeObjectURL(videoPreview);
    };
  }, [imagePreview, videoPreview]);

  function clearMessages() {
    setError("");
    setSuccess("");
    setProgress(0);
    setStatus("");
  }

  function selectImage(file?: File) {
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      setError("Please select a valid image.");
      return;
    }
    clearMessages();
    setImage(file);
    setImagePreview(URL.createObjectURL(file));
    setImageResult("");
  }

  function selectVideo(file?: File) {
    if (!file) return;
    if (!file.type.startsWith("video/")) {
      setError("Please select a valid video.");
      return;
    }
    clearMessages();
    setVideo(file);
    setVideoPreview(URL.createObjectURL(file));
    setVideoResult("");
  }

  async function enhanceImage() {
    if (!image) return;
    setBusy(true);
    clearMessages();
    setStatus("Uploading image...");
    try {
      const form = new FormData();
      form.append("file", image);

      const response = await fetch(`${API}/enhance-image`, {
        method: "POST",
        body: form,
      });

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.detail || "Image enhancement failed.");
      }

      const blob = await response.blob();
      setImageResult(URL.createObjectURL(blob));
      setProgress(100);
      setStatus("Image enhancement complete");
      setSuccess("Your enhanced image is ready.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
      setStatus("");
    } finally {
      setBusy(false);
    }
  }

  async function enhanceVideo() {
    if (!video) return;
    setBusy(true);
    clearMessages();
    setStatus("Uploading video...");

    try {
      const form = new FormData();
      form.append("file", video);

      const response = await fetch(`${API}/enhance`, {
        method: "POST",
        body: form,
      });

      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.detail || "Video upload failed.");
      }

      const data = await response.json();
      const jobId = data.job_id;

      if (!jobId) throw new Error("The server did not return a job ID.");

      let completed = false;

      while (!completed) {
        await new Promise((resolve) => setTimeout(resolve, 1500));

        const progressResponse = await fetch(`${API}/progress/${jobId}`);
        if (!progressResponse.ok) {
          throw new Error("Lost connection to the enhancement server.");
        }

        const job: Job = await progressResponse.json();

        setProgress(Math.min(100, Math.round(job.progress || 0)));
        setStatus(
          job.status === "queued"
            ? "Waiting for GPU..."
            : job.status === "processing"
              ? "Enhancing video frames..."
              : job.status === "completed"
                ? "Preparing download..."
                : "Processing..."
        );

        if (job.status === "failed") {
          throw new Error(job.error || job.message || "Video enhancement failed.");
        }

        if (job.status === "completed") completed = true;
      }

      const downloadResponse = await fetch(`${API}/download/${jobId}`);
      if (!downloadResponse.ok) throw new Error("Could not download enhanced video.");

      const blob = await downloadResponse.blob();
      setVideoResult(URL.createObjectURL(blob));
      setProgress(100);
      setStatus("Video enhancement complete");
      setSuccess("Your enhanced video is ready.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
      setStatus("");
    } finally {
      setBusy(false);
    }
  }

  function addClips(files: FileList | null) {
    if (!files) return;
    const selected = Array.from(files).filter((file) =>
      file.type.startsWith("video/")
    );
    setClips((previous) => [...previous, ...selected]);
    clearMessages();
  }

  function removeClip(index: number) {
    setClips((previous) => previous.filter((_, i) => i !== index));
  }

  function downloadResult(url: string, filename: string) {
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    anchor.click();
  }

  function resetCurrent() {
    clearMessages();
    if (mode === "photo") {
      setImage(null);
      setImagePreview("");
      setImageResult("");
      if (imageInput.current) imageInput.current.value = "";
    } else if (mode === "video") {
      setVideo(null);
      setVideoPreview("");
      setVideoResult("");
      if (videoInput.current) videoInput.current.value = "";
    } else {
      setClips([]);
      if (reelInput.current) reelInput.current.value = "";
    }
  }

  const modes = [
    { id: "photo" as Mode, label: "Pic Studio", icon: ImageIcon },
    { id: "video" as Mode, label: "AI Video", icon: Video },
    { id: "reel" as Mode, label: "Reel Studio", icon: Film },
  ];

  return (
    <div className="jarvis-app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Sparkles size={23} /></div>
          <div>
            <h2>JARVIS</h2>
            <span>CREATIVE STUDIO</span>
          </div>
        </div>

        <div className="sidebar-label">WORKSPACE</div>
        <nav className="navigation">
          {modes.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              className={`nav-item ${mode === id ? "active" : ""}`}
              onClick={() => {
                setMode(id);
                clearMessages();
              }}
            >
              <Icon size={19} />
              <span>{label}</span>
              {mode === id && <span className="nav-dot" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="gpu-card">
            <div className="gpu-heading"><Zap size={15} /> LOCAL AI ENGINE</div>
            <strong>RTX 3050</strong>
            <span>GPU acceleration enabled</span>
            <div className="gpu-status"><i /> ENGINE READY</div>
          </div>
          <span className="version">JARVIS STUDIO · V5.0</span>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">JARVIS <span>/</span> {modes.find((m) => m.id === mode)?.label}</div>
          <div className="topbar-right"><span className="online-dot" /> LOCAL SERVER ONLINE</div>
        </header>

        <section className="workspace">
          <div className="welcome">
            <div>
              <div className="eyebrow"><WandSparkles size={14} /> YOUR PERSONAL AI CREATIVE SUITE</div>
              <h1>
                {mode === "photo" && <>Make every image <span>extraordinary.</span></>}
                {mode === "video" && <>Bring your videos <span>to life.</span></>}
                {mode === "reel" && <>Create your next <span>viral reel.</span></>}
              </h1>
              <p>
                {mode === "photo" && "Restore details, enhance faces and bring clarity to your photos."}
                {mode === "video" && "Enhance video quality locally with your NVIDIA GPU."}
                {mode === "reel" && "Bring your clips together and prepare your next social edit."}
              </p>
            </div>
            <div className="hero-mark"><Sparkles size={34} /></div>
          </div>

          <div className="mode-tabs">
            {modes.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                className={mode === id ? "mode-tab selected" : "mode-tab"}
                onClick={() => {
                  setMode(id);
                  clearMessages();
                }}
              >
                <Icon size={17} /> {label}
              </button>
            ))}
          </div>

          {error && <div className="notice error"><AlertCircle size={18} /> {error}</div>}
          {success && <div className="notice success"><CheckCircle2 size={18} /> {success}</div>}

          {mode === "photo" && (
            <div className="studio-grid">
              <section className="panel upload-panel">
                <div className="panel-heading">
                  <div><span className="step-number">01</span><h3>Upload your image</h3></div>
                  <span className="format-label">JPG · PNG · WEBP</span>
                </div>

                {!image ? (
                  <button className="dropzone" onClick={() => imageInput.current?.click()}>
                    <input
                      ref={imageInput}
                      type="file"
                      accept="image/*"
                      hidden
                      onChange={(e) => selectImage(e.target.files?.[0])}
                    />
                    <div className="upload-icon"><ImageIcon size={28} /></div>
                    <strong>Drop your image here</strong>
                    <span>or browse files from your computer</span>
                    <span className="browse-button"><Upload size={15} /> Choose image</span>
                  </button>
                ) : (
                  <div className="preview-frame">
                    <img src={imagePreview} alt="Original upload" />
                    <button className="remove-button" onClick={resetCurrent}><X size={17} /></button>
                  </div>
                )}

                <div className="engine-info">
                  <Sparkles size={16} />
                  <div><strong>JARVIS Natural Restoration</strong><span>GFPGAN + Real-ESRGAN · Local GPU processing</span></div>
                </div>
                <button className="primary-button" disabled={!image || busy} onClick={enhanceImage}>
                  {busy ? <><Loader2 className="spin" size={18} /> Enhancing image...</> : <><Sparkles size={18} /> AI ENHANCE IMAGE</>}
                </button>
              </section>

              <section className="panel result-panel">
                <div className="panel-heading">
                  <div><span className="step-number">02</span><h3>Enhanced result</h3></div>
                  {imageResult && <span className="ready-label"><CheckCircle2 size={14} /> READY</span>}
                </div>
                {imageResult ? (
                  <>
                    <div className="result-image"><img src={imageResult} alt="Enhanced result" /></div>
                    <button className="primary-button download-button" onClick={() => downloadResult(imageResult, "JARVIS_Enhanced.png")}>
                      <Download size={18} /> DOWNLOAD IMAGE
                    </button>
                  </>
                ) : (
                  <div className="empty-result">
                    <div className="empty-icon"><ImageIcon size={30} /></div>
                    <strong>Your enhanced image will appear here</strong>
                    <span>Upload a photo and start AI restoration.</span>
                  </div>
                )}
              </section>
            </div>
          )}

          {mode === "video" && (
            <div className="studio-grid">
              <section className="panel upload-panel">
                <div className="panel-heading">
                  <div><span className="step-number">01</span><h3>Upload your video</h3></div>
                  <span className="format-label">MP4 · MOV · MKV</span>
                </div>
                {!video ? (
                  <button className="dropzone" onClick={() => videoInput.current?.click()}>
                    <input
                      ref={videoInput}
                      type="file"
                      accept="video/*"
                      hidden
                      onChange={(e) => selectVideo(e.target.files?.[0])}
                    />
                    <div className="upload-icon"><Video size={28} /></div>
                    <strong>Drop your video here</strong>
                    <span>Maximum duration: 30 seconds</span>
                    <span className="browse-button"><Upload size={15} /> Choose video</span>
                  </button>
                ) : (
                  <div className="preview-frame video-frame">
                    <video src={videoPreview} controls />
                    <button className="remove-button" onClick={resetCurrent}><X size={17} /></button>
                  </div>
                )}
                <div className="engine-info">
                  <Sparkles size={16} />
                  <div><strong>JARVIS AI Video Engine</strong><span>Natural restoration · Original audio preserved</span></div>
                </div>
                <button className="primary-button" disabled={!video || busy} onClick={enhanceVideo}>
                  {busy ? <><Loader2 className="spin" size={18} /> Processing video...</> : <><Sparkles size={18} /> AI ENHANCE VIDEO</>}
                </button>
              </section>

              <section className="panel result-panel">
                <div className="panel-heading">
                  <div><span className="step-number">02</span><h3>Enhancement result</h3></div>
                  {videoResult && <span className="ready-label"><CheckCircle2 size={14} /> READY</span>}
                </div>
                {busy && (
                  <div className="progress-area">
                    <div className="progress-top"><span>{status}</span><strong>{progress}%</strong></div>
                    <div className="progress-track"><div style={{ width: `${progress}%` }} /></div>
                    <span className="progress-note">Keep this page open while your GPU processes the video.</span>
                  </div>
                )}
                {videoResult ? (
                  <>
                    <div className="result-video"><video src={videoResult} controls /></div>
                    <button className="primary-button download-button" onClick={() => downloadResult(videoResult, "JARVIS_Enhanced.mp4")}>
                      <Download size={18} /> DOWNLOAD VIDEO
                    </button>
                  </>
                ) : (
                  <div className="empty-result">
                    <div className="empty-icon"><MonitorPlay size={30} /></div>
                    <strong>Your enhanced video will appear here</strong>
                    <span>Processing may take several minutes.</span>
                  </div>
                )}
              </section>
            </div>
          )}

          {mode === "reel" && (
            <section className="panel reel-panel">
              <div className="panel-heading">
                <div><span className="step-number">01</span><h3>Your reel clips</h3></div>
                <span className="format-label">MULTI-CLIP WORKSPACE</span>
              </div>
              <button className="dropzone reel-dropzone" onClick={() => reelInput.current?.click()}>
                <input
                  ref={reelInput}
                  type="file"
                  accept="video/*"
                  multiple
                  hidden
                  onChange={(e) => addClips(e.target.files)}
                />
                <div className="upload-icon"><Clapperboard size={28} /></div>
                <strong>Add videos to your reel</strong>
                <span>Select multiple clips from your computer</span>
                <span className="browse-button"><Plus size={15} /> Add clips</span>
              </button>

              {clips.length > 0 && (
                <div className="clip-list">
                  <div className="clip-list-heading">{clips.length} CLIP{clips.length === 1 ? "" : "S"} ADDED</div>
                  {clips.map((clip, index) => (
                    <div className="clip-row" key={`${clip.name}-${index}`}>
                      <div className="clip-number">{String(index + 1).padStart(2, "0")}</div>
                      <div className="clip-icon"><Video size={18} /></div>
                      <div className="clip-details"><strong>{clip.name}</strong><span>{(clip.size / (1024 * 1024)).toFixed(1)} MB</span></div>
                      <button className="icon-button" onClick={() => removeClip(index)}><X size={17} /></button>
                    </div>
                  ))}
                </div>
              )}

              <div className="reel-settings">
                <div><span>ASPECT RATIO</span><strong>9:16 · Vertical Reel</strong></div>
                <div><span>OUTPUT QUALITY</span><strong>1080p · Full HD</strong></div>
                <div><span>EDITING ENGINE</span><strong>JARVIS Reel Studio</strong></div>
              </div>
              <div className="reel-notice">
                <Film size={18} />
                <div><strong>Reel assembly is the next integration.</strong><span>Your clips can be added here. We'll connect transitions, music, trimming and MP4 export next.</span></div>
              </div>
            </section>
          )}

          {busy && (
            <div className="bottom-status">
              <Loader2 className="spin" size={16} /> {status || "Working..."}
            </div>
          )}

          <footer className="workspace-footer">
            <span>JARVIS CREATIVE STUDIO</span>
            <span>LOCAL PROCESSING · YOUR FILES STAY ON YOUR PC</span>
          </footer>
        </section>
      </main>
    </div>
  );
}
