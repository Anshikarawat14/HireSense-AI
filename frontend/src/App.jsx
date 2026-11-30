import { useRef, useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  CircleAlert,
  ClipboardList,
  Download,
  FileCheck2,
  FileText,
  Heart,
  LoaderCircle,
  Moon,
  ScanSearch,
  ShieldCheck,
  Sparkles,
  Sun,
  Target,
  UploadCloud,
  WandSparkles,
  X,
  Zap,
} from "lucide-react";
import API from "./services/api";

function App() {
  const [theme, setTheme] = useState("light");
  const [page, setPage] = useState("home");
  const [resume, setResume] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const fileInputRef = useRef(null);

  const chooseFile = (file) => {
    setError("");
    if (!file) return;
    const validType = [
      "application/pdf",
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ];
    const extensionIsValid = /\.(pdf|docx)$/i.test(file.name);
    if (!extensionIsValid || (file.type && !validType.includes(file.type))) {
      setResume(null);
      setError("Please choose a PDF or DOCX resume.");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setResume(null);
      setError("Your resume must be 5 MB or smaller.");
      return;
    }
    setResume(file);
  };

  const handleAnalyze = async (event) => {
    event?.preventDefault();
    setError("");
    if (!resume) {
      setError("Please upload your resume first.");
      return;
    }
    if (jobDescription.trim().length < 30) {
      setError("Please enter a job description with at least 30 characters.");
      return;
    }

    const formData = new FormData();
    formData.append("file", resume);
    formData.append("job_description", jobDescription.trim());

    setLoading(true);
    setResult(null);
    try {
      const response = await API.post("/api/jobs/match", formData);
      setResult(response.data);
      setPage("results");
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(
        typeof detail === "string"
          ? detail
          : "Analysis failed. Check that the backend is running and try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    if (!result) return;
    setDownloading(true);
    setError("");
    try {
      const response = await API.post("/api/jobs/download-report", result, {
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([response.data], { type: "application/pdf" }));
      const link = document.createElement("a");
      link.href = url;
      link.download = "HireSense_AI_Resume_Analysis.pdf";
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError("Couldn't generate the PDF report. Please try again.");
    } finally {
      setDownloading(false);
    }
  };

  const startNewAnalysis = () => {
    setResult(null);
    setError("");
    setPage("analyzer");
  };

  const ai = result?.ai_analysis || {};
  const score = Number(result?.match_score ?? 0);
  const scoreLabel = score >= 75 ? "Strong match" : score >= 50 ? "Good starting point" : "Room to improve";

  return (
    <div className={`app-shell theme-${theme}`}>
      <header className="topbar">
        <button className="brand" onClick={() => setPage("home")} aria-label="HireSense home">
          <span className="brand-mark"><Sparkles size={19} /></span>
          <span className="brand-name">HireSense<span> AI</span></span>
        </button>
        <nav className="topnav" aria-label="Main navigation">
          <button className={page === "home" ? "nav-link active" : "nav-link"} onClick={() => setPage("home")}>Home</button>
          <button className={page === "analyzer" ? "nav-link active" : "nav-link"} onClick={startNewAnalysis}>Resume analyzer</button>
          {result && <button className={page === "results" ? "nav-link active" : "nav-link"} onClick={() => setPage("results")}>Your results</button>}
        </nav>
        <div className="topbar-actions">
          <button className="theme-toggle" onClick={() => setTheme(theme === "light" ? "dark" : "light")} aria-label="Toggle color theme">
            {theme === "light" ? <Moon size={17} /> : <Sun size={17} />}
          </button>
          <button className="button button-small button-primary top-cta" onClick={startNewAnalysis}>Start analyzing <ArrowUpRight size={16} /></button>
        </div>
      </header>

      <main>
        {page === "home" && (
          <>
            <section className="hero section-wrap">
              <div className="hero-copy">
                <div className="eyebrow"><span className="eyebrow-dot" /> YOUR NEXT CAREER MOVE, REFINED</div>
                <h1>Make your resume<br />work <span className="gradient-text">smarter.</span></h1>
                <p className="hero-description">Get a clearer picture of how your resume fits a job. Find skill gaps, uncover strengths and make your next application count.</p>
                <div className="hero-actions">
                  <button className="button button-primary" onClick={startNewAnalysis}>Analyze my resume <ArrowRight size={18} /></button>
                  <span className="micro-note"><ShieldCheck size={15} /> No account needed</span>
                </div>
                <div className="hero-proof">
                  <div className="proof-icon"><Zap size={16} /></div>
                  <p><strong>Resume insights, without the guesswork.</strong><br /><span>Upload. Compare. Improve.</span></p>
                </div>
              </div>
              <div className="hero-art" aria-label="Resume analysis preview">
                <div className="art-orbit orbit-one" />
                <div className="art-orbit orbit-two" />
                <div className="preview-card preview-main">
                  <div className="preview-top"><span className="preview-file"><FileText size={16} /></span><span className="preview-dots">•••</span></div>
                  <div className="preview-kicker">RESUME MATCH OVERVIEW</div>
                  <div className="preview-score-row"><strong>78<span>%</span></strong><span className="score-pill"><Check size={12} /> Good match</span></div>
                  <div className="score-track"><span /></div>
                  <div className="preview-divider" />
                  <div className="preview-stat"><span>Skills matched</span><strong>8 <small>/ 10</small></strong></div>
                  <div className="preview-stat"><span>Skill gaps found</span><strong>2</strong></div>
                  <div className="preview-tags"><span>React</span><span>Python</span><span>SQL</span></div>
                </div>
                <div className="floating-note note-top"><span className="note-icon"><WandSparkles size={16} /></span><span><b>AI-powered insights</b><small>Suggestions that make sense</small></span></div>
                <div className="floating-note note-bottom"><span className="note-check"><CheckCircle2 size={18} /></span><span><b>Skill gaps, made clear</b><small>Know what to work on next</small></span></div>
                <div className="art-sparkle sparkle-a">✳</div><div className="art-sparkle sparkle-b">✦</div>
              </div>
            </section>

            <section className="trust-strip"><div className="section-wrap trust-inner"><span>BUILT FOR A MORE FOCUSED JOB SEARCH</span><div><span><FileCheck2 size={16} /> PDF & DOCX</span><span><Sparkles size={16} /> AI INSIGHTS</span><span><Target size={16} /> SKILL MATCHING</span></div></div></section>

            <section className="features section-wrap">
              <div className="section-heading"><div className="eyebrow">A LITTLE MORE CLARITY</div><h2>Know where you stand.<br /><span className="gradient-text">Know what to do next.</span></h2><p>Turn a job description into a practical checklist for your next application.</p></div>
              <div className="feature-grid">
                <article className="feature-card"><div className="feature-icon icon-pink"><ScanSearch size={21} /></div><span className="feature-number">01 / MATCH</span><h3>See the fit</h3><p>Compare the skills in your resume with the requirements in the job description.</p></article>
                <article className="feature-card"><div className="feature-icon icon-lilac"><Target size={21} /></div><span className="feature-number">02 / IDENTIFY</span><h3>Spot the gaps</h3><p>Understand which important skills are present and which ones may be missing.</p></article>
                <article className="feature-card"><div className="feature-icon icon-peach"><WandSparkles size={21} /></div><span className="feature-number">03 / IMPROVE</span><h3>Get useful direction</h3><p>Use AI-generated suggestions to strengthen how you present your experience.</p></article>
              </div>
            </section>

            <section className="bottom-cta section-wrap"><div><div className="eyebrow">YOUR NEXT APPLICATION STARTS HERE</div><h2>A better application begins<br />with a <span className="gradient-text">clearer picture.</span></h2></div><button className="button button-light" onClick={startNewAnalysis}>Start your analysis <ArrowRight size={18} /></button><div className="cta-decoration">✳</div></section>
          </>
        )}

        {page === "analyzer" && (
          <section className="workspace section-wrap">
            <div className="workspace-heading"><div><div className="eyebrow">LET'S GET YOU MATCH-READY</div><h1>Resume <span className="gradient-text">analyzer.</span></h1><p>Give us your resume and the job description. We'll take it from there.</p></div><div className="step-indicator"><span className="step-current">01</span><span />02<span />03</div></div>
            <form onSubmit={handleAnalyze} className="analyzer-grid">
              <div className="input-panel">
                <div className="panel-heading"><span className="panel-icon"><FileText size={19} /></span><div><h2>Your resume</h2><p>Upload the latest version</p></div><span className="required-label">REQUIRED</span></div>
                <div className={`dropzone ${dragging ? "dragging" : ""} ${resume ? "has-file" : ""}`} onDragOver={(e) => { e.preventDefault(); setDragging(true); }} onDragLeave={() => setDragging(false)} onDrop={(e) => { e.preventDefault(); setDragging(false); chooseFile(e.dataTransfer.files?.[0]); }} onClick={() => fileInputRef.current?.click()} role="button" tabIndex={0} onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") fileInputRef.current?.click(); }}>
                  <input ref={fileInputRef} type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" onChange={(e) => chooseFile(e.target.files?.[0])} hidden />
                  {resume ? <><div className="upload-symbol uploaded"><FileCheck2 size={26} /></div><h3>{resume.name}</h3><p>{(resume.size / 1024).toFixed(0)} KB · Ready to analyze</p><span className="replace-file">Choose a different file</span></> : <><div className="upload-symbol"><UploadCloud size={27} /></div><h3>Drop your resume here</h3><p>or <span>browse files</span> from your device</p><div className="file-types"><span>PDF</span><span>DOCX</span><span>MAX 5 MB</span></div></>}
                </div>
                <div className="privacy-note"><ShieldCheck size={16} /><span>Your resume is processed for this analysis and isn't saved to a permanent resume library.</span></div>
              </div>

              <div className="input-panel jd-panel">
                <div className="panel-heading"><span className="panel-icon panel-icon-lilac"><ClipboardList size={19} /></span><div><h2>Job description</h2><p>Paste the role you're aiming for</p></div><span className="required-label">REQUIRED</span></div>
                <textarea className="jd-input" value={jobDescription} onChange={(e) => { setJobDescription(e.target.value); setError(""); }} placeholder="Paste the full job description here...&#10;&#10;Include responsibilities, required skills, qualifications and experience so the analysis has enough context." maxLength={20000} />
                <div className="textarea-footer"><span>Be as detailed as possible for more useful insights.</span><span>{jobDescription.length.toLocaleString()} / 20,000</span></div>
              </div>
              {error && <div className="error-message"><CircleAlert size={17} />{error}</div>}
              <div className="analyzer-footer"><div className="secure-caption"><LockIcon /> Your files are not stored permanently.</div><button className="button button-primary analyze-button" type="submit" disabled={loading}>{loading ? <><LoaderCircle className="spin" size={18} /> Analyzing your resume...</> : <>Analyze my resume <Sparkles size={17} /></>}</button></div>
            </form>
            <div className="process-hint"><span><CheckCircle2 size={16} /> Resume parsing</span><ChevronRight size={14} /><span><CheckCircle2 size={16} /> Skill comparison</span><ChevronRight size={14} /><span><Sparkles size={16} /> AI recommendations</span></div>
          </section>
        )}

        {page === "results" && result && (
          <section className="results-section section-wrap">
            <div className="results-heading"><div><div className="eyebrow"><span className="eyebrow-dot" /> ANALYSIS COMPLETE</div><h1>Your resume, <span className="gradient-text">decoded.</span></h1><p>Here's how your resume lines up with the job description.</p></div><button className="button button-outline" onClick={startNewAnalysis}>New analysis <ArrowUpRight size={16} /></button></div>
            {error && <div className="error-message"><CircleAlert size={17} />{error}</div>}
            <div className="results-top-grid">
              <div className="score-card">
                <div className="score-card-head"><div><span className="result-overline">OVERALL MATCH SCORE</span><h2>Your compatibility</h2></div><span className="score-badge"><Sparkles size={14} /> AI + skills analysis</span></div>
                <div className="score-content"><div className="score-ring" style={{ "--score": `${Math.max(0, Math.min(score, 100)) * 3.6}deg` }}><div><strong>{Math.round(score)}<small>%</small></strong><span>match score</span></div></div><div className="score-verdict"><span className="verdict-dot" /><h3>{scoreLabel}</h3><p>{ai.match_summary || "Your resume has been compared with the skills identified in the job description."}</p></div></div>
                <div className="score-disclaimer">This score reflects recognized skill overlap. It is not a prediction of hiring or selection probability.</div>
              </div>
              <div className="stats-card"><span className="result-overline">SKILL BREAKDOWN</span><h2>The numbers</h2><div className="stat-row"><span className="stat-icon stat-green"><Check size={17} /></span><div><strong>{result.matched_skills?.length || 0}</strong><span>Matched skills</span></div></div><div className="stat-row"><span className="stat-icon stat-rose"><X size={17} /></span><div><strong>{result.missing_skills?.length || 0}</strong><span>Missing skills</span></div></div><div className="stat-row"><span className="stat-icon stat-lilac"><Target size={17} /></span><div><strong>{result.required_skills?.length || 0}</strong><span>Required skills detected</span></div></div></div>
            </div>

            <div className="skills-grid">
              <div className="result-panel"><div className="result-panel-title"><div><span className="panel-icon panel-icon-green"><CheckCircle2 size={18} /></span><h2>Skills you matched</h2></div><span className="count-chip green-chip">{result.matched_skills?.length || 0}</span></div>{result.matched_skills?.length ? <div className="skill-chips">{result.matched_skills.map((skill) => <span className="skill-chip matched-chip" key={skill}><Check size={13} />{skill}</span>)}</div> : <p className="empty-copy">No matching skills were identified by the keyword matcher.</p>}</div>
              <div className="result-panel"><div className="result-panel-title"><div><span className="panel-icon panel-icon-rose"><Target size={18} /></span><h2>Skills to work on</h2></div><span className="count-chip rose-chip">{result.missing_skills?.length || 0}</span></div>{result.missing_skills?.length ? <div className="skill-chips">{result.missing_skills.map((skill) => <span className="skill-chip missing-chip" key={skill}>{skill}</span>)}</div> : <p className="empty-copy">No missing skills were identified from the recognized job requirements.</p>}</div>
            </div>

            <div className="result-panel ai-panel"><div className="ai-panel-heading"><div className="ai-heading-icon"><Sparkles size={20} /></div><div><span className="result-overline">YOUR AI CAREER ASSISTANT</span><h2>Insights that move you forward</h2></div></div>
              {ai.experience_relevance && <div className="ai-section"><h3>Experience relevance</h3><p>{ai.experience_relevance}</p></div>}
              {ai.strengths?.length > 0 && <div className="ai-section"><h3>What you're doing well</h3><ul className="insight-list">{ai.strengths.map((item, i) => <li key={i}><CheckCircle2 size={16} />{item}</li>)}</ul></div>}
              {ai.improvement_suggestions?.length > 0 && <div className="ai-section"><h3>Recommended next steps</h3><ul className="suggestion-list">{ai.improvement_suggestions.map((item, i) => <li key={i}><span>{String(i + 1).padStart(2, "0")}</span>{item}</li>)}</ul></div>}
              {ai.resume_improvements?.length > 0 && <div className="ai-section"><h3>Ways to strengthen your resume</h3><ul className="insight-list">{ai.resume_improvements.map((item, i) => <li key={i}><ArrowUpRight size={16} />{item}</li>)}</ul></div>}
              {ai.missing_skills?.length > 0 && <div className="ai-section"><h3>Additional AI-identified skill gaps</h3><div className="skill-chips">{ai.missing_skills.map((skill) => <span className="skill-chip missing-chip" key={skill}>{skill}</span>)}</div></div>}
              {!ai.experience_relevance && !ai.strengths?.length && !ai.improvement_suggestions?.length && !ai.resume_improvements?.length && <p className="empty-copy">AI insights were not included in this response. You can still use the skill breakdown above.</p>}
            </div>
            <div className="results-actions"><div><h3>Want to keep these insights?</h3><p>Download a PDF copy of your resume analysis.</p></div><button className="button button-primary" onClick={handleDownload} disabled={downloading}>{downloading ? <><LoaderCircle className="spin" size={17} /> Preparing PDF...</> : <><Download size={17} /> Download report</>}</button></div>
          </section>
        )}
      </main>

      <footer className="site-footer"><div className="footer-brand"><span className="brand-mark"><Sparkles size={16} /></span> HireSense AI</div><span>Make your next career move with more clarity.</span><span className="footer-made">Made for your next step</span></footer>
    </div>
  );
}

function LockIcon() {
  return <ShieldCheck size={15} />;
}

export default App;
