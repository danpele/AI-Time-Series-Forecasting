// ============================================================
// AITS course data (English only). Rendered by assets/site.js.
// AI for Time Series Forecasting -- master's and doctoral level, Bucharest University of Economic Studies.
// TODO(programme/ECTS): study programme, semester and ECTS are not set yet; update ui.subtitle, overview and footer.
// Chapter links: { type, href[, colab][, label] } for an existing file,
// { type, soon: true } for an item still in preparation (shown greyed, no link).
// Each chapter switches from SOON() to real links when it is built (names: python3 latex/aits_chapters.py).
// The {en: ...} shape of the strings is kept from the sister-course sites; there is no other language.
// ============================================================
(function () {
    const REPO = 'https://github.com/danpele/AI-Time-Series-Forecasting';
    const TREE = REPO + '/tree/main/';
    const COLAB = 'https://colab.research.google.com/github/danpele/AI-Time-Series-Forecasting/blob/main/';
    const TSA_SITE = 'https://danpele.github.io/Time-Series-Analysis/';
    const ATS_SITE = 'https://danpele.github.io/Advanced-Time-Series/';
    const ext = (href, text) => `<a href="${href}" target="_blank" rel="noopener">${text}</a>`;

    // helpers for chapter links
    const pdf = (type, href, label) => (label ? { type, href, label } : { type, href });
    const soon = type => ({ type, soon: true });
    const nb = (path, label) => Object.assign({ type: 'notebook', href: REPO + '/blob/main/' + path, colab: COLAB + path }, label ? { label } : {});
    const NB_LECT = { en: 'Lecture notebook' };
    const NB_SEM = { en: 'Seminar notebook' };
    const ql = path => ({ type: 'quantlets', href: TREE + path });
    // a chapter still in preparation: every item greyed out
    const SOON = () => ({
        en: [soon('slides'), soon('seminar'), Object.assign(soon('notebook'), { label: NB_LECT }),
            Object.assign(soon('notebook'), { label: NB_SEM }), soon('quantlets')]
    });
    // pdf(...), nb(..., NB_LECT / NB_SEM) and ql(...) give the real links when a chapter goes live
    void pdf; void nb; void ql;

    window.AITS_DATA = {
        repo: REPO,

        // Chapters (num) whose web lecture (web/chN.html) and interactive page (interactive/chN.html) are published:
        // site.js shows the "Web page" and "Interactive" buttons after the slides only for these. Add N when the page is
        // built and checked (latex/WEB_GUIDE.md, latex/INTERACTIVE_GUIDE.md), then bump the ?v= keys in index.html.
        webReady: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
        interactiveReady: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],

        // ---------------------------------------------------------------
        // UI strings
        // ---------------------------------------------------------------
        ui: {
            en: {
                pageTitle: 'AI for Time Series Forecasting - Course Website',
                courseTitle: 'AI for Time Series Forecasting',
                // TODO(programme/ECTS): add the study programme and semester when they are set
                subtitle: "Master's and doctoral level | Bucharest University of Economic Studies",
                nav: { home: 'Home', chapters: 'Chapters', project: 'Project', quizzes: 'Quizzes', resources: 'Resources', contact: 'Contact' },
                overview: 'Course Overview',
                objectives: 'Learning Objectives',
                heroTag: 'When does an AI forecaster really beat a strong statistical baseline? Global machine learning, deep architectures, time series foundation models and large language models, each tested with leakage-free, statistically sound evaluation in Python.',
                heroCta1: 'Explore the chapters',
                heroCta2: 'Team project',
                heroCta3: 'Attendance form',
                qrTeachers: 'For instructors: attendance QR code',
                qrLecture: 'lecture',
                qrSeminar: 'seminar',
                teacherBtn: 'Attendance',
                teacherPrompt: 'Sign in with the instructor Google account to see the attendance QR code.',
                teacherDenied: 'This account has no instructor access.',
                close: 'Close',
                formulas: 'Key Formulas',
                chapters: 'Course Chapters',
                chapter: 'Chapter',
                chapterShort: 'Ch',
                comingSoon: 'In preparation',
                comingSoonShort: 'in preparation',
                chapterSoon: 'The materials of this chapter are in preparation.',
                selfStudy: 'Self-study',
                quantinar: 'Related courses on Quantinar',
                links: {
                    slides: 'Lecture Slides', web: 'Web page', interactive: 'Interactive', slidesExtra: 'Additional Slides', seminar: 'Seminar', seminarExtra: 'Additional Seminar',
                    notebook: 'Notebook', quantlets: 'Quantlets', colab: 'Open in Colab'
                },
                projectTitle: 'Team Project',
                aiTitle: 'Using AI in this course',
                quizzes: 'Chapter Quizzes',
                quizIntro: 'Each attempt draws up to 20 questions at random from the chapter bank and shuffles the answers. An answer is locked once selected. The quizzes count for 20% of the final grade; only your first attempt at each quiz is graded, later attempts are practice. A score is recorded only when you are signed in with your ASE account.',
                loginPrompt: 'Sign in with your ASE Google account (@ase.ro or @stud.ase.ro) to take the quizzes.',
                loginRequired: 'Sign in above with your ASE Google account to see this quiz.',
                loginWrongDomain: 'Please use your ASE account (@ase.ro or @stud.ase.ro).',
                saving: 'Saving your score...',
                saved: 'Your score has been recorded.',
                saveExpired: 'Your session has expired: sign out, sign in again and recalculate.',
                saveFailed: 'The score could not be saved. Please try again or tell the instructor.',
                loggedAs: 'Logged in as',
                logout: 'Logout',
                quizSoon: 'The quiz for this chapter will be published together with its materials.',
                question: 'Question',
                correct: 'Correct!',
                incorrect: 'Incorrect.',
                correctIs: 'The correct answer is',
                calc: 'Calculate Score',
                reset: 'New attempt',
                score: 'Score',
                unanswered: 'questions unanswered',
                verdicts: ['Keep practising!', 'Keep studying!', 'Good job!', 'Excellent!'],
                detailed: 'Detailed Results',
                colQ: 'Q', colQuestion: 'Question', colCorrect: 'Correct answer', colYours: 'Your answer', colResult: 'Result',
                resources: 'Resources',
                bibliography: 'Bibliography',
                dataSources: 'Data sources',
                contact: 'Contact',
                instructor: 'Lecturer',
                seminarCard: 'Seminar',
                seminarRole: 'Seminar instructor',
                office: 'Office Hours',
                officeText: 'By appointment',
                footer: 'AI for Time Series Forecasting | Bucharest University of Economic Studies'
            }
        },

        // ---------------------------------------------------------------
        // Overview cards and objectives
        // ---------------------------------------------------------------
        overview: {
            en: [
                // TODO(programme/ECTS): study programme, semester, academic year and ECTS still to be set
                { h: 'Course', p: ['AI for Time Series Forecasting', "Master's and doctoral level", '14 lectures and 14 seminars (2 hours of lecture and 2 hours of seminar per week)', 'Taught in English'] },
                { h: 'Prerequisites', p: [`${ext(TSA_SITE, 'Time Series Analysis')} (Chapters 0–10) or an equivalent course in time series econometrics`, 'Python with numpy, pandas and scikit-learn', 'Basic neural networks'] },
                { h: 'Assessment', p: ['Team project and individual oral defence: 70% (doctoral students add an original extension)', 'Chapter quizzes: 20%', 'Attendance: 10%', 'No written exam'] },
                { h: 'Main textbooks', p: [`Hyndman, Athanasopoulos, Garza, Challu, Mergenthaler &amp; Olivares, ${ext('https://otexts.com/fpppy/', '<em>Forecasting: Principles and Practice, the Pythonic Way</em>')}, OTexts, 2025 (free online)`, `Petropoulos et al., ${ext('https://doi.org/10.1016/j.ijforecast.2021.11.001', 'Forecasting: theory and practice')}, <em>International Journal of Forecasting</em>, 2022 (open access)`, `Benidis et al., ${ext('https://arxiv.org/abs/2004.10240', 'Deep learning for time series forecasting: tutorial and literature survey')}, <em>ACM Computing Surveys</em>, 2022`, `Joseph &amp; Tackes, ${ext('https://github.com/PacktPublishing/Modern-Time-Series-Forecasting-with-Python-2E', '<em>Modern Time Series Forecasting with Python</em>')} (2nd ed.), Packt, 2024`] },
                { h: 'Tools', p: ['Nixtla (statsforecast, mlforecast, neuralforecast, hierarchicalforecast), GluonTS, Darts', 'chronos-forecasting, timesfm, uni2ts, tirex, tabpfn-time-series; fev for evaluation; Hugging Face transformers and peft', 'Jupyter / Google Colab (CPU or a free GPU), GitHub, Quantlet, Quantinar'] }
            ]
        },
        objectives: {
            en: [
                'Set up leakage-free forecasting experiments: rolling-origin backtests, honest baselines, and scale-free and probabilistic scores',
                'Build and tune global ML and deep forecasters (LightGBM, DeepAR, N-HiTS, TFT, PatchTST) with standard libraries: Nixtla, GluonTS, Darts',
                'Explain how time series foundation models are pretrained (tokenisation, patching, output heads, synthetic data), and use them zero-shot, with covariates and after fine-tuning',
                'Read LLM-for-time-series claims critically: ablations, contamination and the gap between benchmark and deployment',
                'Quantify uncertainty with proper scoring rules and conformal prediction under dependence',
                'Compare forecasters statistically (Diebold–Mariano, model confidence set) on public benchmarks: GIFT-Eval, fev-bench, TIME',
                'Replicate and extend a landmark paper in a reproducible repository, with AI use declared and AI errors documented'
            ]
        },

        // ---------------------------------------------------------------
        // Key formulas (shown in a collapsible box on the chapter card); added chapter by chapter
        // ---------------------------------------------------------------
        formulas: [],

        // ---------------------------------------------------------------
        // Chapters 1-14 (one lecture and one seminar each). `id` is the stable key (quizzes, anchors, tabs);
        // `num` is only the display order. Titles as in latex/aits_chapters.py (TITLES).
        // ---------------------------------------------------------------
        chapters: [
            {
                id: 'workflow', num: 1,
                title: { en: 'Forecasting workflow, baselines and validation' },
                topics: { en: ['Forecasting tasks and horizons; local and global models; naive, seasonal naive and drift baselines', 'MAE, RMSE, MASE, RMSSE and the pitfalls of sMAPE', 'Rolling-origin cross-validation, purging and embargo; look-ahead and target leakage'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter1_forecasting_workflow_baselines_validation.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar1_forecasting_workflow_baselines_validation.pdf'),
                        nb('notebooks/EN/chapter1_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter1_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_01')]
                }
            },
            {
                id: 'stat-benchmarks', num: 2,
                title: { en: 'Statistical benchmarks at scale and the M competitions' },
                topics: { en: ['ETS, ARIMA, Theta and AutoARIMA at scale; forecast combinations', 'Lessons from M3, M4 and M5: why machine learning once lost'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter2_statistical_benchmarks_m_competitions.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar2_statistical_benchmarks_m_competitions.pdf'),
                        nb('notebooks/EN/chapter2_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter2_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_02')]
                }
            },
            {
                id: 'ml-global', num: 3,
                title: { en: 'Machine learning for forecasting: global models, features and gradient boosting' },
                topics: { en: ['Reduction to regression: recursive, direct and MIMO strategies', 'Lags, calendar and Fourier features, target transforms', 'Global LightGBM, cross-learning and SHAP'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter3_machine_learning_global_models_boosting.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar3_machine_learning_global_models_boosting.pdf'),
                        nb('notebooks/EN/chapter3_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter3_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_03')]
                }
            },
            {
                id: 'probabilistic', num: 4,
                title: { en: 'Probabilistic forecasting: quantiles, distributions and proper scoring rules' },
                topics: { en: ['Quantile regression and the pinball loss; CRPS, weighted quantile loss and the energy score', 'Calibration, sharpness and the PIT', 'Distributional heads (Student-t, negative binomial, mixtures) and sample paths'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter4_probabilistic_forecasting_scoring_rules.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar4_probabilistic_forecasting_scoring_rules.pdf'),
                        nb('notebooks/EN/chapter4_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter4_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_04')]
                }
            },
            {
                id: 'conformal', num: 5,
                title: { en: 'Conformal prediction for time series' },
                topics: { en: ['Split conformal prediction, exchangeability and its failure', 'EnbPI, ACI, weighted conformal prediction and conformal PID', 'Conformalising the quantiles of foundation models'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter5_conformal_prediction_time_series.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar5_conformal_prediction_time_series.pdf'),
                        nb('notebooks/EN/chapter5_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter5_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_05')]
                }
            },
            {
                id: 'neural-seq', num: 6,
                title: { en: 'Neural networks for sequences: RNN, LSTM, TCN and DeepAR' },
                topics: { en: ['MLP refresher; RNN, LSTM and GRU; TCN; sequence-to-sequence models', 'DeepAR: likelihood training, scaling and covariates; global deep models'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter6_neural_networks_sequences_deepar.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar6_neural_networks_sequences_deepar.pdf'),
                        nb('notebooks/EN/chapter6_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter6_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_06')]
                }
            },
            {
                id: 'basis-expansion', num: 7,
                title: { en: 'Neural basis expansion and MLP forecasters: N-BEATS, N-HiTS and TiDE' },
                topics: { en: ['Residual stacking and interpretable trend and seasonality bases', 'Multi-rate sampling and hierarchical interpolation; dense encoders (TiDE)'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter7_neural_basis_expansion_nbeats_nhits_tide.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar7_neural_basis_expansion_nbeats_nhits_tide.pdf'),
                        nb('notebooks/EN/chapter7_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter7_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_07')]
                }
            },
            {
                id: 'transformers', num: 8,
                title: { en: 'Attention and Transformers for forecasting' },
                topics: { en: ['Attention refresher; Informer and Autoformer', 'TFT: variable selection, quantile output and interpretability', 'PatchTST (patching, channel independence) and iTransformer'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter8_attention_transformers_forecasting.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar8_attention_transformers_forecasting.pdf'),
                        nb('notebooks/EN/chapter8_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter8_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_08')]
                }
            },
            {
                id: 'linear-debate', num: 9,
                title: { en: 'Simple beats complex? Linear and mixer models and the long-horizon benchmark debate' },
                topics: { en: ['DLinear and NLinear, TSMixer, TimesNet', 'Benchmark pathologies: ETT and Weather, normalisation, the drop-last bug, the look-back window; reproducibility'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter9_linear_mixer_models_benchmark_debate.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar9_linear_mixer_models_benchmark_debate.pdf'),
                        nb('notebooks/EN/chapter9_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter9_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_09')]
                }
            },
            {
                id: 'tsfm-1', num: 10,
                title: { en: 'Time series foundation models I: pretraining, tokenisation and zero-shot forecasting' },
                topics: { en: ['From NLP to time series; pretraining corpora and synthetic data (KernelSynth)', 'Scaling and quantisation tokens (Chronos), patches and decoder-only design (TimesFM), any-variate attention (Moirai); Lag-Llama, TimeGPT, MOMENT, TTM', 'The zero-shot protocol; the same zero-shot forecast in the browser (TSFM.ai playground) and in Python'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter10_foundation_models_pretraining_zero_shot.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar10_foundation_models_pretraining_zero_shot.pdf'),
                        nb('notebooks/EN/chapter10_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter10_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_10')]
                }
            },
            {
                id: 'tsfm-2', num: 11,
                title: { en: 'Time series foundation models II: the 2026 generation (multivariate, covariates, scaling, fine-tuning)' },
                topics: { en: ['Native multivariate and covariate models: TimesFM-3, Chronos-2, Chronos-3, TiRex-2, t0-gamma', 'Scaling (Toto 2.0, Timer-S1, Sundial, Time-MoE) and small, fast models (Timestral, TimeH2O, Moirai 2.0); tabular foundation models for time series (TabPFN-TS, TabICLv2)', 'Fine-tuning and zero-shot use, LoRA, in-context fine-tuning; licences, cost and latency', 'Model catalogues: licence, size, inference cost and accuracy of the pretrained models of fev-bench; scaling inside a model family'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter11_foundation_models_2026_generation.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar11_foundation_models_2026_generation.pdf'),
                        nb('notebooks/EN/chapter11_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter11_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_11')]
                }
            },
            {
                id: 'llm-ts', num: 12,
                title: { en: 'Large language models for time series: prompting, reprogramming, multimodal context and agents' },
                topics: { en: ['LLMTime, PromptCast, Time-LLM and OFA reprogramming, and the ablation critique', 'Context-aided forecasting (Context is Key, the modality gap); time-series language models (ChatTS, OpenTSLM, PostTime); text-steered foundation models (Chronos-3, STRIDE); the LLM as planner for foundation models', 'Reasoning and RL-tuned forecasters; forecasting agents; foundation models as tools of LLM agents (MCP forecasting servers)'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter12_large_language_models_time_series.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar12_large_language_models_time_series.pdf'),
                        nb('notebooks/EN/chapter12_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter12_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_12')]
                }
            },
            {
                id: 'evaluation', num: 13,
                title: { en: 'Evaluating AI forecasters: benchmarks, leakage, contamination and statistical comparison' },
                topics: { en: ['Benchmark design: Monash, GIFT-Eval, fev-bench, BOOM, TIME, Impermanent (temporal drift), QuitoBench (regimes and context length), ARFBench (anomalies) and living benchmarks; do rankings survive a change of benchmark?', 'Pretraining-data leakage and contamination, including the test-data leakage declared on the leaderboards, and leakage through library defaults (cross-learning in batched calls); evaluation of text-steered forecasts; vendor claims and independent leaderboards; aggregation of relative scores', 'Diebold–Mariano, the model confidence set and multiple testing; calibration of foundation models'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter13_evaluating_ai_forecasters.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar13_evaluating_ai_forecasters.pdf'),
                        nb('notebooks/EN/chapter13_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter13_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_13')]
                }
            },
            {
                id: 'practice', num: 14,
                title: { en: 'Forecasting in practice: hierarchies, intermittent demand, decisions and deployment' },
                topics: { en: ['Hierarchical reconciliation (MinT); intermittent demand (Croston, TSB, zero-inflated heads)', 'The value of forecasts for decisions: cost-based evaluation, the newsvendor, battery arbitrage', 'Monitoring and drift, compute and carbon cost, responsible use; project presentations'] },
                links: {
                    en: [pdf('slides', 'EN/Courses/chapter14_forecasting_in_practice.pdf'),
                        pdf('seminar', 'EN/Seminars/seminar14_forecasting_in_practice.pdf'),
                        nb('notebooks/EN/chapter14_lecture_notebook.ipynb', NB_LECT), nb('notebooks/EN/chapter14_seminar_notebook.ipynb', NB_SEM),
                        ql('Quantlets/Ch_14')]
                }
            }
        ],

        // ---------------------------------------------------------------
        // Team project (section #project) and AI policy
        // ---------------------------------------------------------------
        project: {
            en: [
                { h: 'The project', p: ['Teams of up to 3 students replicate a landmark paper of the course (one of the landmark readings of the chapters, or another paper approved by the instructor) and extend it, with a leakage-free evaluation against strong statistical baselines.', '<strong>Doctoral students</strong> must add an original extension: for example a new dataset, a new evaluation or a new method.'] },
                { h: 'Deliverables and weights (70% of the final grade)', p: ['<strong>Proposal and pre-registration: 5%</strong> (team). The research question, the paper to replicate, the data, the baselines and the evaluation design (scores, tests, rolling origins), fixed before any model is trained. For every foundation model used: its licence (commercial use allowed or not), size, context length and covariate support, taken from the model\'s own page (catalogues such as <a href="https://tsfm.ai/models" target="_blank" rel="noopener">TSFM.ai</a> help to find them).', '<strong>Replication and extension: 15%</strong> (team). A GitHub repository whose code reproduces every number and chart (runnable in Colab), a short report in the format of a paper, <code>AI_USE.md</code> and <code>AI_ERRORS.md</code>.', '<strong>Individual oral defence: 50%</strong>. Each member is examined separately (format and rubric below).'] },
                { h: 'The oral defence', p: ['Individual, about 15 minutes per student: 5 minutes of presentation of the student\'s own contribution (the part of the project the student led), then 10 minutes of questions on the code, the method and the results.', 'Rubric (100 points; the defence grade is the score divided by 10): mastery of the method 25; ownership of the code and data 20; evaluation and interpretation 25; replication and robustness 20; research integrity and AI use 10.', 'A student who cannot explain the code they submitted cannot pass. No AI tools during the defence.'] },
                { h: 'Grading criteria', p: ['A faithful replication, or a documented explanation of why a published number cannot be reproduced; an extension that answers a new question; an honest out-of-sample evaluation without leakage, with statistical comparison of the forecasters.', 'Grades can differ between the members of a team, following the oral defence.'] },
                { h: 'Rest of the grade', p: ['Chapter quizzes: 20% (online, with the ASE account; the first attempt at each quiz is graded).', 'Attendance: 10%.', 'There is no written exam.'] }
            ]
        },
        aiPolicy: {
            en: ['AI tools are allowed and must be declared in <code>AI_USE.md</code>: the tool, the purpose, the prompts, and what was kept or changed', '<code>AI_ERRORS.md</code> documents at least three errors of AI tools caught by the team (a wrong formula, an invented reference, information leakage, wrong code) and how each was detected', 'Undeclared use of AI tools counts as plagiarism', 'Every number, piece of code and reference obtained with AI is checked by the team: references against their DOI or arXiv page, code against the data', 'No AI tools during the oral defence: each member must explain the methods, the code and the results', 'Every lecture ends with a section on AI for scientific discovery, and every seminar includes the critique of an AI answer']
        },

        // ---------------------------------------------------------------
        // Resources (URLs from SYLLABUS.md and RESURSE.md, section B)
        // ---------------------------------------------------------------
        resources: [
            { icon: '&#128187;', href: REPO, en: ['GitHub Repository', 'Slides, seminars, notebooks and Quantlets'] },
            { icon: '&#128218;', href: TSA_SITE, en: ['Time Series Analysis (TSA)', 'The prerequisite course: Chapters 0–10'] },
            { icon: '&#128218;', href: ATS_SITE, en: ['Advanced Time Series Analysis and Forecasting (ATS)', 'The sister master\'s course: forecast evaluation, ML, foundation models and conformal prediction'] },
            { icon: '&#128214;', href: 'https://otexts.com/fpppy/', en: ['FPP, the Pythonic Way (free online)', 'Forecasting: Principles and Practice in Python, with a chapter on foundation models'] },
            { icon: '&#128214;', href: 'https://otexts.com/fpp3/', en: ['FPP3 (free online)', 'Hyndman &amp; Athanasopoulos, Forecasting: Principles and Practice'] },
            { icon: '&#128214;', href: 'https://doi.org/10.1016/j.ijforecast.2021.11.001', en: ['Forecasting: theory and practice', 'Petropoulos et al. (2022), open-access review'] },
            { icon: '&#128214;', href: 'https://github.com/PacktPublishing/Modern-Time-Series-Forecasting-with-Python-2E', en: ['Modern Time Series Forecasting with Python', 'Joseph &amp; Tackes (2nd ed., 2024): code repository'] },
            { icon: '&#128295;', href: 'https://nixtlaverse.nixtla.io/', en: ['Nixtla', 'statsforecast, mlforecast, neuralforecast, hierarchicalforecast'] },
            { icon: '&#128295;', href: 'https://ts.gluon.ai/', en: ['GluonTS', 'Probabilistic deep forecasting models'] },
            { icon: '&#128295;', href: 'https://unit8co.github.io/darts/', en: ['Darts', 'Forecasting library with statistical, ML and deep models'] },
            { icon: '&#127942;', href: 'https://huggingface.co/spaces/Salesforce/GIFT-Eval', en: ['GIFT-Eval leaderboard', 'General time series forecasting benchmark'] },
            { icon: '&#127942;', href: 'https://huggingface.co/spaces/autogluon/fev-bench', en: ['fev-bench leaderboard', 'Forecasting benchmark with covariates'] },
            { icon: '&#129517;', href: 'https://tsfm.ai/', en: ['TSFM.ai', 'Directory of time series foundation models: model cards and licences, side-by-side benchmarks (fev-bench, GIFT-Eval, BOOM, TIME and others) and an in-browser playground'] },
            { icon: '&#127891;', img: 'logos/qr_logo.png', href: 'https://quantinar.com', en: ['Quantinar', 'P2P platform with advanced courses'] },
            { icon: '&#128190;', img: 'logos/ql_logo.png', href: 'https://quantlet.com', en: ['Quantlet', 'Reproducible code for every chart'] },
            { icon: '&#127963;', img: 'logos/ida_square.png', href: 'https://theida.net', en: ['IDA', 'Institute for Digital Assets'] }
        ],

        dataSources: [
            { name: 'FRED', href: 'https://fred.stlouisfed.org', en: 'US macroeconomic and financial data (St. Louis Fed), including the FRED-MD database' },
            { name: 'Eurostat', href: 'https://ec.europa.eu/eurostat/data/database', en: 'European macroeconomic series' },
            { name: 'ECB Data Portal', href: 'https://data.ecb.europa.eu/', en: 'European Central Bank: exchange rates, interest rates, euro-area series' },
            { name: 'BNR', href: 'https://www.bnr.ro', en: 'National Bank of Romania: reference exchange rates' },
            { name: 'Monash Forecasting Repository', href: 'https://forecastingdata.org/', en: 'Benchmark data sets (M4, tourism, electricity and more)' },
            { name: 'Binance public data', href: 'https://data.binance.vision/', en: 'Historical crypto market data' }
        ],

        // core reading (SYLLABUS.md); chapter references are added with the chapters
        bibliography: [
            'Benidis, K., Rangapuram, S. S., Flunkert, V., Wang, Y., et al. (2022). <a href="https://arxiv.org/abs/2004.10240" target="_blank" rel="noopener">Deep learning for time series forecasting: tutorial and literature survey</a>. <em>ACM Computing Surveys</em>.',
            'Hyndman, R. J., Athanasopoulos, G., Garza, A., Challu, C., Mergenthaler, M., &amp; Olivares, K. G. (2025). <a href="https://otexts.com/fpppy/" target="_blank" rel="noopener"><em>Forecasting: Principles and Practice, the Pythonic Way</em></a>. OTexts.',
            'Joseph, M., &amp; Tackes, J. (2024). <a href="https://github.com/PacktPublishing/Modern-Time-Series-Forecasting-with-Python-2E" target="_blank" rel="noopener"><em>Modern Time Series Forecasting with Python</em></a> (2nd ed.). Packt.',
            'Petropoulos, F., Apiletti, D., Assimakopoulos, V., Babai, M. Z., et al. (2022). <a href="https://doi.org/10.1016/j.ijforecast.2021.11.001" target="_blank" rel="noopener">Forecasting: theory and practice</a>. <em>International Journal of Forecasting</em>, 38(3), 705–871.'
        ],

        contact: {
            name: 'Prof. dr. Daniel Traian Pele',
            email: 'danpele@ase.ro',
            en: ['Bucharest University of Economic Studies', 'Department of Statistics and Econometrics', 'Faculty of Cybernetics, Statistics and Economic Informatics', 'Romanian Academy, Institute for Economic Forecasting'],
            // The whole course is published under the lecturer's name: no seminar card
            seminar: null
        },

        footerLogos: [
            ['https://www.ase.ro', 'logos/ase_logo.png', 'ASE'],
            ['https://www.theida.net/', 'logos/ida_logo.png', 'IDA'],
            ['https://quantinar.com', 'logos/qr_logo.png', 'Quantinar'],
            ['https://quantlet.com', 'logos/ql_logo.png', 'Quantlet'],
            ['https://ai4efin.ase.ro', 'logos/ai4efin_logo.png', 'AI4EFin'],
            ['https://www.digital-finance-msca.com/', 'logos/msca_logo.png', 'MSCA Digital Finance'],
            ['https://blockchain-research-center.com/', 'logos/brc_logo.png', 'Blockchain Research Center'],
            ['https://ipe.ro/new/', 'logos/acad_logo.png', 'Romanian Academy']
        ],

        // Quiz banks register themselves here by chapter id (see assets/quizzes/<id>.js)
        quizzes: {}
    };
})();
