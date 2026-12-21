import streamlit as st


def render_landing_page() -> None:
    st.markdown(
        """
        <style>
        .landing-main {padding:24px 4.5% 34px; border-radius:24px; color:#f8fafc;
            background:radial-gradient(ellipse at 82% 86%,#34206e 0,transparent 48%),
                       linear-gradient(120deg,#0b1026 0%,#11143b 58%,#0d102c 100%);
            font-family:Inter,"Segoe UI",sans-serif;}
        .landing-hero {display:grid; grid-template-columns:1.2fr 1fr; align-items:center; gap:24px; padding:24px 0;}
        .landing-copy h1 {margin:16px 0; color:#f8fafc; font-size:clamp(36px,3.8vw,52px); font-weight:700; line-height:1.08;}
        .landing-copy h1 span {color:#b76cff;}
        .landing-copy p {max-width:580px; color:#dedcf0; font-size:20px; line-height:1.55;}
        .landing-badge {display:inline-block; padding:8px 14px; border:1px solid #a86cff; border-radius:30px; background:#28214d; color:#f0e9ff; font-size:14px;}
        .landing-ctas {display:flex; gap:12px; margin-top:22px;}
        .landing-ctas a {display:inline-block; padding:11px 18px; border:1px solid #b69cff; border-radius:12px; color:#fff !important; text-decoration:none !important; font-weight:700;}
        .landing-ctas a:first-child {border-color:transparent; background:linear-gradient(100deg,#9333ea,#7c3aed);}
        .landing-checks {display:flex; flex-wrap:wrap; gap:18px; margin-top:22px; color:#eeeafa; font-size:14px;}
        .landing-checks span:before {content:"✓"; margin-right:7px; color:#22c55e; font-weight:900;}
        .landing-preview {padding:16px; border:1px solid #c17aff; border-radius:22px;
            background:linear-gradient(145deg,rgba(63,40,128,.8),rgba(17,26,63,.95));
            box-shadow:0 0 26px rgba(170,76,255,.3);}
        .preview-files {display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:10px; margin-bottom:16px;}
        .preview-file {min-height:60px; display:flex; flex-direction:column; justify-content:center; padding:10px 12px;
            border-radius:13px; background:#f6f3ff; color:#17152b; font-size:13px;}
        .preview-file strong {font-size:14px;}
        .preview-arrow {color:#fff; font-size:22px;}
        .preview-report {display:grid; grid-template-columns:140px 1fr; align-items:center; gap:16px;
            padding:16px; border:1px solid #5b5693; border-radius:17px; background:rgba(9,15,43,.78);}
        .score-ring {width:128px; height:128px; display:flex; flex-direction:column; align-items:center; justify-content:center;
            border:9px solid #22c55e; border-right-color:#178d62; border-radius:50%; color:#fff;}
        .score-ring strong {font-size:34px; line-height:1;}
        .score-ring span {margin-top:5px; color:#d9d7e8; font-size:12px;}
        .preview-lines {display:grid; gap:12px;}
        .preview-line {display:flex; flex-wrap:wrap; align-items:center; gap:7px; padding-bottom:10px;
            border-bottom:1px solid #34365f; color:#f2efff; font-size:13px;}
        .preview-line:last-child {padding-bottom:0; border:0;}
        .preview-tag {padding:5px 8px; border-radius:18px; background:#33355d; color:#e7e4ff; font-size:12px;}
        .preview-apply {margin-left:auto; padding:7px 11px; border-radius:20px; background:#22c55e; color:#092312; font-weight:800;}
        .landing-section {margin-top:18px; padding:28px 4.5%; border:1px solid rgba(193,122,255,.28); border-radius:22px;
            background:radial-gradient(ellipse at 82% 86%,rgba(72,40,142,.7) 0,transparent 48%),
                       linear-gradient(120deg,#171333 0%,#211744 58%,#171333 100%);
            color:#f8fafc; box-shadow:0 12px 30px rgba(10,8,28,.2); position:relative;}
        .landing-section:not(.pricing-section)::before {
            content:""; position:absolute; inset:0; pointer-events:none; z-index:0;
            background:
                radial-gradient(2px 2px at 12% 22%,rgba(255,255,255,.9) 45%,transparent 100%),
                radial-gradient(2px 2px at 34% 74%,rgba(216,180,254,.9) 45%,transparent 100%),
                radial-gradient(2px 2px at 61% 18%,rgba(255,255,255,.8) 45%,transparent 100%),
                radial-gradient(2px 2px at 86% 66%,rgba(196,181,253,.9) 45%,transparent 100%);
            animation: sparkle-twinkle 4s ease-in-out infinite alternate;
        }
        .landing-section:not(.pricing-section)::after {
            content:""; position:absolute; inset:0; pointer-events:none; z-index:0;
            clip-path:inset(0 round 22px);
            background:linear-gradient(110deg,transparent 35%,rgba(196,181,253,.1) 50%,transparent 65%);
            transform:translateX(-100%);
            animation: section-shimmer 9s ease-in-out infinite;
        }
        .landing-section:not(.pricing-section) > * {position:relative; z-index:1;}
        .landing-section h2 {margin:0 0 22px; text-align:center; color:#f8fafc; font-size:36px;}
        .section-ticker {overflow:hidden; margin:0 auto 20px; padding:9px 0; border-top:1px solid rgba(196,181,253,.24);
            border-bottom:1px solid rgba(196,181,253,.24); color:#e9d5ff; font-size:12px; font-weight:700;
            letter-spacing:.12em; white-space:nowrap;}
        .ticker-track {display:flex; width:max-content; animation:ticker-scroll 26s linear infinite;}
        .ticker-track span {padding-right:42px;}
        .landing-section:hover .ticker-track {animation-play-state:paused;}
        @keyframes ticker-scroll {to {transform:translateX(-50%);}}
        @keyframes sparkle-twinkle {from {opacity:.18;} to {opacity:.55;}}
        @keyframes section-shimmer {0%,15% {transform:translateX(-100%);} 65%,100% {transform:translateX(100%);}}
        .steps-grid {display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:14px;}
        .step-card {position:relative; min-height:112px; display:flex; align-items:center; gap:9px; padding:12px;
            border:1px solid #51457c; border-radius:16px; background:linear-gradient(145deg,#302354,#211a40);
            color:#f8fafc; box-shadow:0 5px 14px rgba(9,7,24,.2);
            transition:transform .2s ease,box-shadow .2s ease;}
        .step-card:hover {transform:translateY(-3px); box-shadow:0 9px 22px rgba(124,58,237,.28);}
        .step-card:not(:last-child):after {content:"→"; position:absolute; right:-15px; z-index:2; color:#9333ea; font-size:21px; font-weight:800;}
        .step-number {flex:0 0 32px; display:grid; place-items:center; width:32px; height:32px; border-radius:50%; background:#9333ea; color:#fff; font-weight:800;}
        .step-icon {font-size:24px;}
        .step-card strong {display:block; margin-bottom:5px; font-size:14px;}
        .step-card small {color:#d9d7e8; font-size:12px; line-height:1.4;}
        .feature-grid {display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:14px;}
        .feature-card {padding:20px; border:1px solid #51457c; border-radius:16px; background:linear-gradient(145deg,#302354,#211a40);
            color:#f8fafc; box-shadow:0 7px 20px rgba(9,7,24,.2); transition:transform .2s ease;}
        .feature-card:hover {transform:translateY(-3px);}
        .feature-icon {display:block; margin-bottom:12px; color:#9333ea; font-size:28px;}
        .feature-card strong {display:block; margin-bottom:7px; font-size:17px;}
        .feature-card p {margin:0; color:#dedcf0; font-size:14px; line-height:1.5;}
        .pricing-section {text-align:center;}
        .pricing-section p {max-width:720px; margin:0 auto 18px; color:#dedcf0; line-height:1.6;}
        .pricing-section a {display:inline-block; padding:10px 18px; border-radius:11px; background:#9333ea; color:#fff !important; text-decoration:none !important; font-weight:700;}
        @media (max-width:850px) {
            .landing-hero {grid-template-columns:1fr; gap:26px;}
            .steps-grid {grid-template-columns:repeat(2,minmax(0,1fr));}
            .feature-grid {grid-template-columns:repeat(2,minmax(0,1fr));}
        }
        @media (max-width:560px) {
            .landing-main {padding:18px 5% 26px;}
            .landing-copy h1 {font-size:34px;}
            .landing-copy p {font-size:15px;}
            .preview-report {grid-template-columns:1fr; justify-items:center;}
            .preview-lines {width:100%;}
            .steps-grid,.feature-grid {grid-template-columns:1fr;}
            .step-card:not(:last-child):after {content:"↓"; right:50%; top:auto; bottom:-21px;}
            .landing-section {padding:22px 5%;}
            .landing-section h2 {font-size:28px;}
        }
        @media (prefers-reduced-motion:reduce) {
            .ticker-track, .landing-section:not(.pricing-section)::before,
            .landing-section:not(.pricing-section)::after {animation:none !important;}
            .step-card, .feature-card {transition:none !important;}
        }
        </style>
        <main class="landing-main" id="home">
          <section class="landing-hero">
            <div class="landing-copy">
              <span class="landing-badge">✦ &nbsp; AI-powered job match and resume review</span>
              <h1>Boost Your Job Application<br><span>with AI</span></h1>
              <p>Upload your resume and job description to get an AI-powered matching score, skill gap analysis, and personalized recommendations. Know whether you should apply before you hit submit!</p>
              <div class="landing-ctas">
                <a href="/demo">▶ &nbsp; Try Demo</a>
                <a href="/login">♙ &nbsp; Login / Sign Up</a>
              </div>
              <div class="landing-checks"><span>Instant match score</span><span>Skill gap analysis</span><span>Apply recommendation</span></div>
            </div>
            <div class="landing-preview" aria-label="Example match report preview">
              <div class="preview-files">
                <div class="preview-file"><strong>Resume</strong><span>Your uploaded resume</span></div>
                <span class="preview-arrow">⇄</span>
                <div class="preview-file"><strong>Job Description</strong><span>Paste a role description</span></div>
              </div>
              <div class="preview-report">
                <div class="score-ring"><strong>82%</strong><span>Example match</span></div>
                <div class="preview-lines">
                  <div class="preview-line"><strong>✓ Matching skills</strong><span class="preview-tag">Python</span><span class="preview-tag">SQL</span><span class="preview-tag">NLP</span></div>
                  <div class="preview-line"><strong>! Missing skills</strong><span class="preview-tag">Docker</span><span class="preview-tag">Kubernetes</span></div>
                  <div class="preview-line"><strong>Recommendation</strong><span class="preview-apply">Recommended to apply</span></div>
                </div>
              </div>
            </div>
          </section>
        </main>
        <section class="landing-section" id="how-it-works">
          <h2>How It Works</h2>
          <div class="section-ticker" aria-label="Upload, match, and review your results">
            <div class="ticker-track">
              <span>UPLOAD RESUME ✦ ADD A JOB DESCRIPTION ✦ MATCH YOUR SKILLS ✦ REVIEW YOUR SCORE ✦</span>
              <span aria-hidden="true">UPLOAD RESUME ✦ ADD A JOB DESCRIPTION ✦ MATCH YOUR SKILLS ✦ REVIEW YOUR SCORE ✦</span>
            </div>
          </div>
          <div class="steps-grid">
            <div class="step-card"><span class="step-number">1</span><span class="step-icon">📤</span><div><strong>Upload Resume</strong><small>Upload a PDF or DOCX resume</small></div></div>
            <div class="step-card"><span class="step-number">2</span><span class="step-icon">📄</span><div><strong>Upload Job Description</strong><small>Add the role you want</small></div></div>
            <div class="step-card"><span class="step-number">3</span><span class="step-icon">🔎</span><div><strong>Extract Information</strong><small>Identify skills and experience</small></div></div>
            <div class="step-card"><span class="step-number">4</span><span class="step-icon">🧠</span><div><strong>AI Matching Analysis</strong><small>Compare your profile with requirements</small></div></div>
            <div class="step-card"><span class="step-number">5</span><span class="step-icon">📊</span><div><strong>Get Results</strong><small>Review your score and suggestions</small></div></div>
          </div>
        </section>
        <section class="landing-section" id="features">
          <h2>Features</h2>
          <div class="section-ticker" aria-label="Resume matching, skill gaps, and application guidance">
            <div class="ticker-track">
              <span>RESUME–JOB MATCHING ✦ SKILL GAP ANALYSIS ✦ RESUME INSIGHTS ✦ APPLY WITH CONFIDENCE ✦</span>
              <span aria-hidden="true">RESUME–JOB MATCHING ✦ SKILL GAP ANALYSIS ✦ RESUME INSIGHTS ✦ APPLY WITH CONFIDENCE ✦</span>
            </div>
          </div>
          <div class="feature-grid">
            <article class="feature-card"><span class="feature-icon">🎯</span><strong>Resume–JD Matching</strong><p>Understand how your resume fits a job.</p></article>
            <article class="feature-card"><span class="feature-icon">✦</span><strong>Skill Gap Analysis</strong><p>Find skills and experience to strengthen.</p></article>
            <article class="feature-card"><span class="feature-icon">✎</span><strong>Resume Improvement</strong><p>Review practical suggestions for your profile.</p></article>
            <article class="feature-card"><span class="feature-icon">✓</span><strong>Apply Recommendation</strong><p>Use your report to decide whether to apply.</p></article>
          </div>
        </section>
        <section class="landing-section pricing-section" id="pricing">
          <h2>Simple, transparent pricing</h2>
          <p>This project currently has no subscription or payment system. If you use AI analysis, charges may apply to the API account configured for the app.</p>
          <a href="/demo">Try Demo</a>
        </section>
        """,
        unsafe_allow_html=True,
    )
