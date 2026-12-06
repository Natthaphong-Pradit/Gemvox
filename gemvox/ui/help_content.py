# ========================================================================
# WELCOME SCREEN & FIRST-RUN GUIDED SETUP TOUR (Gemvox v1.2.3)
# ========================================================================
WELCOME_TOUR_STEPS = {
    "en": [
        {
            "title": "Welcome to Gemvox Studio v1.2.3.1",
            "body": (
                "Welcome to Gemvox — your accessible desktop studio for Google Gemini Text-to-Speech "
                "and Live Document Reading.\n\n"
                "Gemvox is engineered from the ground up for both blind/visually impaired creators (NVDA, JAWS, Narrator) "
                "and sighted audio producers.\n\n"
                "KEY HIGHLIGHTS:\n"
                "  1. Direct Active Screen Reader Output: Zero SAPI 5 voice collisions.\n"
                "  2. 100% Keyboard-Driven: Fast Alt+Mnemonics and Ctrl+1..7 tab switching.\n"
                "  3. Complete Gemini TTS Suite: Single Speaker, Multi-Speaker Dialogue, "
                "Voice Design, Voice Replication, and 30+ Studio Voices.\n"
                "  4. NEW in v1.2.3 — Live Document Reader (Ctrl+6): Page- & paragraph-aware reading "
                "with Gemini Multimodal OCR (scanned PDFs & images), Dual-Engine Live Playback "
                "(Gemini TTS Pre-fetch Queue & Gemini Live), and Document Q&A (Chat, Summarize & Translate).\n\n"
                "Press 'Next Step (Alt+N)' to learn how to set up your API Key in 1 minute, or press "
                "'Go to Settings Now (Alt+G)' to configure your studio immediately."
            )
        },
        {
            "title": "Step 1: Configure Your Gemini API Key & Language (Ctrl+7)",
            "body": (
                "Before generating speech or using Live Document Reader, Gemvox requires a Google Gemini API Key:\n\n"
                "HOW TO SET UP YOUR API KEY:\n"
                "  1. Click 'Go to Settings Now (Alt+G)' below (or press Ctrl+7 anytime).\n"
                "  2. In the Settings tab, press 'Get API Key (Alt+G)' to open Google AI Studio in your web browser.\n"
                "  3. Copy your API key and paste it into the 'Gemini API Key (Alt+K)' box.\n"
                "     * Use the Show Key toggle to briefly inspect your key (auto-masks after 10 seconds).\n"
                "  4. Optional: Press 'Test Connection (Alt+C)' to verify your key.\n"
                "  5. Choose your preferred Interface Language: English (Default) or Thai (ภาษาไทย).\n"
                "  6. Press 'Save Settings (Alt+S)'. Gemvox will offer to restart so your new settings take full effect.\n\n"
                "Security Note: Your API key is stored separately with machine-bound Windows encryption (secrets.dat), "
                "keeping your credentials safe and preserved across future app updates."
            )
        },
        {
            "title": "Step 2: Navigating Tabs & Generating Your First Audio",
            "body": (
                "Once your API key is saved, creating studio-quality speech is effortless:\n\n"
                "HOW TO GENERATE SPEECH:\n"
                "  1. Press Ctrl+1 for Single Speaker TTS or Ctrl+2 for Multi-Speaker Dialogue (or press Alt+T to open the Tabs menu).\n"
                "  2. When switching tabs with Left/Right arrows or Ctrl+1..7, focus stays locked on the Tab header "
                "until you press Tab (or a direct shortcut like Alt+X) to enter the workspace.\n"
                "  3. In Single Speaker TTS, press Alt+X to focus the text box and type your script, optionally press Alt+I "
                "to insert vocal tags (<sigh>, <laugh>, <short pause>), or press Alt+B to pick a delivery style.\n"
                "  4. Load documents (.txt, .md, .docx, .pdf, .html) with Ctrl+O, or fetch Google Docs links with Ctrl+G.\n"
                "  5. Press Ctrl+Enter (or Alt+G) to synthesize speech! Press Ctrl+I anytime to check synthesis progress.\n"
                "  6. Press Alt+P to Play/Pause, Alt+Q to Stop, and Ctrl+S to save as a 24kHz WAV file."
            )
        },
        {
            "title": "Step 3: Live Document Reader, Gemini OCR & Document Q&A (Ctrl+6)",
            "body": (
                "Read long PDFs, scanned books, Word documents, web pages, and images live without waiting:\n\n"
                "HOW TO USE LIVE DOCUMENT READER:\n"
                "  1. Press Ctrl+6 to open the 'Live Document Reader' tab.\n"
                "  2. Press Alt+D (or Ctrl+O) to open a PDF, DOCX, TXT, HTML, or Image file — or Alt+U (Ctrl+G) for Google Docs/URLs.\n"
                "     * Scanned PDF pages and images are automatically transcribed via Gemini Multimodal OCR.\n"
                "     * Optionally enter a PDF page range (e.g. 1-5) before opening.\n"
                "  3. Choose your Live Engine (Alt+E): 'Gemini TTS Pre-fetch Queue' (verbatim accuracy with lookahead) "
                "or 'Gemini Live' (ultra-low latency WebSocket streaming).\n"
                "  4. Live Controls: Alt+P (Play/Pause), Alt+Q (Stop), Alt+Up/Down (Prev/Next Paragraph), "
                "Alt+PageUp/PageDown (Prev/Next Page), Ctrl+Shift+P (Speed), and Ctrl+S (Export WAV).\n"
                "  5. Document Q&A: Press Alt+K to ask any question about the current page or entire document (Alt+C), "
                "press Alt+M to Summarize, Alt+L to Translate, or Alt+B to hear the AI answer read aloud.\n"
                "  6. Press F1 at any time to open the complete 7-chapter User Guide."
            )
        }
    ],
    "th": [
        {
            "title": "ยินดีต้อนรับสู่ Gemvox Studio v1.2.3.1",
            "body": (
                "ยินดีต้อนรับสู่ Gemvox — สตูดิโอสังเคราะห์เสียงพูด AI และระบบอ่านเอกสารสด "
                "ขับเคลื่อนด้วย Google Gemini\n\n"
                "โปรแกรมนี้ได้รับการออกแบบให้เข้าถึงได้อย่างสมบูรณ์แบบสำหรับผู้ใช้ Screen Reader (NVDA, JAWS, Narrator) "
                "ควบคู่กับดีไซน์ระดับสตูดิโอที่สวยงามและใช้งานง่ายสำหรับผู้ใช้ทุกคน\n\n"
                "จุดเด่นสำคัญ:\n"
                "  1. ส่งเสียงพูดผ่าน Active Screen Reader โดยตรง: ไม่มีเสียง SAPI 5 มาพูดแทรกหรือตีกัน\n"
                "  2. ควบคุมด้วยคีย์บอร์ดได้ 100%: มีปุ่มลัด Alt+ตัวอักษรครบทุกปุ่มโดยไม่ชนกับเมนูบาร์ และสลับแท็บด้วย Ctrl+1 ถึง 7\n"
                "  3. ครบทุกฟีเจอร์ของ Gemini TTS: พูดเดี่ยว, บทสนทนาหลายผู้พูด, ออกแบบเสียงใหม่, "
                "โคลนนิ่งเสียงพูด และคลังเสียงสตูดิโอกว่า 30 เสียง\n"
                "  4. ใหม่ใน v1.2.3 — Live Document Reader (Ctrl+6): อ่านเอกสารแยกหน้าและย่อหน้า "
                "รองรับ PDF สแกนและรูปภาพด้วย Gemini OCR, ระบบอ่านสด Dual-Engine "
                "(Gemini TTS Pre-fetch Queue และ Gemini Live) พร้อมช่องถาม-ตอบเอกสาร (Document Q&A / สรุป / แปล)\n\n"
                "กดปุ่ม 'ขั้นตอนถัดไป (Alt+N)' เพื่อดูวิธีตั้งค่าเริ่มต้น หรือกดปุ่ม 'ไปที่หน้าการตั้งค่าทันที (Alt+G)' เพื่อเริ่มตั้งค่าได้เลยครับ"
            )
        },
        {
            "title": "ขั้นตอนที่ 1: การตั้งค่า Gemini API Key และภาษาของโปรแกรม (Ctrl+7)",
            "body": (
                "ก่อนเริ่มสังเคราะห์เสียงพูดหรือใช้ Live Document Reader กรุณาตั้งค่ารหัสเชื่อมต่อ Gemini API Key ดังนี้:\n\n"
                "วิธีตั้งค่าอย่างเป็นระบบ:\n"
                "  1. กดปุ่ม 'ไปที่หน้าการตั้งค่าทันที (Alt+G)' ด้านล่างนี้ (หรือกด Ctrl+7 ได้ตลอดเวลา)\n"
                "  2. ในหน้าการตั้งค่า กดปุ่ม 'รับรหัส API Key (Alt+G)' เพื่อเปิดหน้าเว็บ Google AI Studio บนเบราว์เซอร์\n"
                "  3. คัดลอก API Key มาวางในช่อง 'รหัส Gemini API Key (Alt+K)'\n"
                "     * สามารถกดปุ่ม 'แสดงคีย์' เพื่อตรวจดูชั่วคราวได้ (ระบบจะซ่อนอัตโนมัติใน 10 วินาที)\n"
                "  4. กดปุ่ม 'ทดสอบการเชื่อมต่อ (Alt+C)' เพื่อตรวจสอบความพร้อมใช้งาน\n"
                "  5. เลือกภาษาของโปรแกรม (Interface Language) ระหว่าง English (ค่าเริ่มต้น) หรือ ไทย (Thai)\n"
                "  6. กดปุ่ม 'บันทึกการตั้งค่า (Alt+S)' โปรแกรมจะถามเพื่อรีสตาร์ทให้การตั้งค่ามีผลสมบูรณ์\n\n"
                "ความปลอดภัย: API Key จะถูกเข้ารหัสผูกกับเครื่องและแยกเก็บไว้ใน secrets.dat อย่างปลอดภัย "
                "และจะไม่สูญหายเมื่ออัปเดตโปรแกรมในอนาคต"
            )
        },
        {
            "title": "ขั้นตอนที่ 2: การสำรวจแท็บและเริ่มสังเคราะห์เสียงพูดครั้งแรก",
            "body": (
                "เมื่อตั้งค่า API Key เรียบร้อยแล้ว คุณสามารถสร้างเสียงพูดคุณภาพสูงได้ง่ายๆ ดังนี้:\n\n"
                "ขั้นตอนการใช้งานหลัก:\n"
                "  1. กด Ctrl+1 สำหรับสังเคราะห์เสียงพูดเดี่ยว หรือ Ctrl+2 สำหรับบทสนทนาหลายผู้พูด (หรือกด Alt+T เพื่อเปิดเมนูแท็บ)\n"
                "  2. เมื่อเลื่อนดูแท็บด้วยลูกศรซ้าย/ขวา หรือ Ctrl+1 ถึง 7 โฟกัสจะล็อกอยู่บนหัวแท็บก่อนเสมอ "
                "เมื่อต้องการเข้าใช้งานจึงค่อยกดปุ่ม Tab (หรือกดคีย์ลัดอย่าง Alt+X เพื่อกระโดดเข้าช่องข้อความทันที)\n"
                "  3. ในหน้าเสียงพูดเดี่ยว กด Alt+X เพื่อเข้าช่องพิมพ์ข้อความ กด Alt+I เพื่อแทรกแท็กเสียงธรรมชาติ (<sigh>, <laugh>, <short pause>) "
                "หรือกด Alt+B เพื่อเลือกพรีเซ็ตอารมณ์เสียง\n"
                "  4. โหลดไฟล์เอกสาร (.txt, .md, .docx, .pdf, .html) ด้วยปุ่ม Ctrl+O หรือดึงข้อความจากลิงก์ Google Docs ด้วย Ctrl+G\n"
                "  5. กด Ctrl+Enter (หรือ Alt+G) เพื่อสั่งสังเคราะห์เสียงทันที! และกด Ctrl+I เพื่อฟังความคืบหน้าได้ตลอดเวลา\n"
                "  6. กด Alt+P เพื่อเล่น/พักเสียง, Alt+Q เพื่อหยุด และกด Ctrl+S เพื่อบันทึกเป็นไฟล์ WAV"
            )
        },
        {
            "title": "ขั้นตอนที่ 3: อ่านเอกสารสด Live Document Reader, OCR และถาม-ตอบ (Ctrl+6)",
            "body": (
                "อ่านไฟล์ PDF ยาวๆ, หนังสือสแกน, เอกสาร Word, หน้าเว็บ และรูปภาพแบบสดๆ ได้ทันทีโดยไม่ต้องรอสร้างทั้งไฟล์:\n\n"
                "วิธีใช้งาน Live Document Reader:\n"
                "  1. กด Ctrl+6 เพื่อเปิดแท็บ 'อ่านเอกสารสด (Live Reader)'\n"
                "  2. กด Alt+D (หรือ Ctrl+O) เพื่อเปิดไฟล์ PDF, DOCX, TXT, HTML หรือรูปภาพ — หรือ Alt+U (Ctrl+G) สำหรับ Google Docs/เว็บเพจ\n"
                "     * หน้า PDF ที่เป็นภาพสแกนและไฟล์รูปภาพจะถูกแปลงเป็นข้อความอัตโนมัติด้วย Gemini OCR\n"
                "     * สามารถระบุช่วงหน้า PDF (เช่น 1-5) ก่อนเปิดไฟล์ได้\n"
                "  3. เลือกเอนจินอ่านสด (Alt+E): 'Gemini TTS Pre-fetch Queue' (อ่านตรงตัวแม่นยำพร้อมโหลดย่อหน้าถัดไปล่วงหน้า) "
                "หรือ 'Gemini Live' (สตรีมเสียงสดความหน่วงต่ำ)\n"
                "  4. คีย์ลัดควบคุมสด: Alt+P (อ่าน/พัก), Alt+Q (หยุด), Alt+Up/Down (ย่อหน้าก่อน/ถัดไป), "
                "Alt+PageUp/PageDown (หน้าก่อน/ถัดไป), Ctrl+Shift+P (ปรับความเร็ว) และ Ctrl+S (ส่งออกไฟล์เสียง WAV)\n"
                "  5. ถาม-ตอบเอกสาร (Document Q&A): กด Alt+K เพื่อพิมพ์ถาม AI เกี่ยวกับหน้าปัจจุบันหรือทั้งเอกสาร (Alt+C), "
                "กด Alt+M เพื่อสรุปเนื้อหา, Alt+L เพื่อแปลภาษา หรือ Alt+B เพื่อฟังเสียงอ่านคำตอบ\n"
                "  6. กดปุ่ม F1 ได้ตลอดเวลาเพื่อเปิดคู่มือการใช้งานฉบับสมบูรณ์ทั้ง 7 บท"
            )
        }
    ]
}



# ========================================================================
# SYSTEMATIC VISUAL & ACCESSIBLE HELP MODE (F1) - Gemvox v1.2.3
# ========================================================================
HELP_SECTIONS = {
    "en": [
        {
            "title": "1. Quick Start, Setup & API Key Security",
            "content": (
                "====================================================================\n"
                "1. QUICK START, SETUP & API KEY SECURITY (STEP-BY-STEP)\n"
                "====================================================================\n\n"
                "Welcome to Gemvox Studio v1.2.3.1! Follow these 4 steps to start:\n\n"
                "STEP 1: OBTAIN & SAVE YOUR GEMINI API KEY\n"
                "  1. Press Ctrl+7 to open the 'Settings' tab.\n"
                "  2. Press Alt+G ('Get API Key') to open Google AI Studio in your web browser.\n"
                "  3. Create or copy your API key, then paste it into 'Gemini API Key (Alt+K)'.\n"
                "     * You can toggle 'Show Key' to inspect your key safely (auto-masks after 10 seconds).\n"
                "  4. Press Alt+C ('Test Connection') to verify that your key is active.\n"
                "  5. Press Alt+S ('Save Settings'). Gemvox will prompt to restart so all changes take effect.\n\n"
                "SECURITY & STORAGE (v1.2.2+):\n"
                "  * Your API key is encrypted with machine-bound Windows DPAPI protection and stored "
                "separately in secrets.dat (decoupled from config.json).\n"
                "  * Environment variable GEMINI_API_KEY (or .env) takes priority when configured.\n"
                "  * Your configuration is automatically preserved across future app updates.\n\n"
                "STEP 2: CHOOSE YOUR LANGUAGE & DEFAULTS\n"
                "  * In Settings (Ctrl+7), use 'Interface Language (Alt+L)' to switch between English (Default) "
                "and Thai (ภาษาไทย).\n"
                "  * Choose your preferred Default Model and Default Voice.\n\n"
                "STEP 3: GENERATE SPEECH OR READ DOCUMENTS LIVE\n"
                "  * Press Ctrl+1 ('Single Speaker TTS'), type text (Alt+X), and press Ctrl+Enter to synthesize.\n"
                "  * Press Ctrl+I anytime during synthesis to hear estimated progress and remaining time.\n"
                "  * Or press Ctrl+6 ('Live Document Reader') to open PDFs/DOCX/images and listen live!\n\n"
                "STEP 4: PLAY & EXPORT WAV AUDIO\n"
                "  * Audio plays automatically upon generation (if Auto-play is enabled).\n"
                "  * Press Alt+P to Play/Pause, Alt+Q to Stop, and Ctrl+S to save 24kHz WAV audio."
            )
        },
        {
            "title": "2. Tab Navigation & Screen Reader Architecture",
            "content": (
                "====================================================================\n"
                "2. TAB NAVIGATION & SCREEN READER ARCHITECTURE\n"
                "====================================================================\n\n"
                "Gemvox is designed with zero unlabeled controls and 100% native Win32 accessibility:\n\n"
                "DIRECT ACTIVE SCREEN READER OUTPUT:\n"
                "  * All progress and status announcements are routed directly to your active screen reader "
                "(NVDA via bundled nvdaControllerClient32/64.dll, JAWS via COM API, ZDSR, PC Talker, etc.).\n"
                "  * Windows SAPI 5 fallback is completely removed so voices never clash or overlap.\n\n"
                "HOW TAB CONTROL FOCUS LOCK WORKS:\n"
                "  1. Jump to any of the 7 tabs using Ctrl+1 through Ctrl+7 (or Alt+1 through Alt+7), "
                "or open the Tabs menu with Alt+T.\n"
                "     * Tab 1 (Ctrl+1): Single Speaker TTS\n"
                "     * Tab 2 (Ctrl+2): Multi-Speaker Dialogue\n"
                "     * Tab 3 (Ctrl+3): Voice Design Studio\n"
                "     * Tab 4 (Ctrl+4): Voice Replication\n"
                "     * Tab 5 (Ctrl+5): Voice Library\n"
                "     * Tab 6 (Ctrl+6): Live Document Reader\n"
                "     * Tab 7 (Ctrl+7): Settings & API Key\n"
                "  2. You can also cycle tabs using Ctrl+Tab (Next) and Ctrl+Shift+Tab (Previous).\n"
                "  3. When a tab is selected, focus stays cleanly locked on the Tab Control header.\n"
                "  4. Use Left/Right Arrow keys to browse tabs, then press TAB (or any direct control shortcut "
                "such as Alt+X) when you are ready to enter the controls inside that tab.\n\n"
                "NATIVE TEXT AREA, FOCUS RECOVERY & ACCESSIBLE PROGRESS:\n"
                "  * Multiline text boxes use native Win32 RICHEDIT50W for accurate blank-line and word/line reading.\n"
                "  * Returning via Alt+Tab or closing dialogs automatically re-syncs QAccessible/Win32 focus.\n"
                "  * During synthesis, Gemvox announces start, 50%, and completion milestones without interrupting "
                "navigation; press Ctrl+I anytime for an on-demand progress update."
            )
        },
        {
            "title": "3. Single Speaker TTS, Styles & Vocal Tags (Ctrl+1)",
            "content": (
                "====================================================================\n"
                "3. SINGLE SPEAKER TTS, STYLES & VOCAL TAGS (CTRL+1)\n"
                "====================================================================\n\n"
                "STEP-BY-STEP WORKFLOW:\n"
                "  1. Focus Text Input (Alt+X): Type or paste the transcript you want spoken verbatim.\n"
                "  2. Insert Inline Vocal Tags (Alt+I): Opens the Vocal Tag Picker dialog.\n"
                "     * Use Up/Down Arrows to choose tags like <short pause>, <long pause>, <sigh>, "
                "<laugh>, <whisper>, <gasp>, or <yawn>.\n"
                "     * Press Enter to insert the tag at your exact cursor position.\n"
                "  3. Select Model (Alt+M) & Voice (Alt+V):\n"
                "     * Choose between Gemini 2.5 Flash, 3.1 Flash, 2.5 Pro, or 3.8 Flash TTS models.\n"
                "     * Press Alt+U ('Audition Voice') to hear a preview of the selected voice.\n"
                "  4. Press Alt+B ('Browse Styles') or Alt+C ('Create Custom Style') for reusable presets.\n"
                "  5. Check Text & Script Statistics anytime with Ctrl+T.\n"
                "  6. Generate (Ctrl+Enter / Alt+G): Synthesizes and saves the WAV file automatically.\n\n"
                "LOADING DOCUMENTS & GOOGLE DOCS LINKS:\n"
                "  * Press Ctrl+O (File -> Open Document / Script File...) to import .txt, .md, .script, "
                ".docx (Word), .pdf, or .html/.htm files directly into the active tab.\n"
                "  * Press Ctrl+G (File -> Open Google Docs / Web URL...) to fetch text from a Google Docs link "
                "or web page. For Google Docs, make sure sharing is set to 'Anyone with the link -> Viewer'; "
                "if restricted, Gemvox will alert you with step-by-step sharing instructions."
            )
        },
        {
            "title": "4. Multi-Speaker Conversational Dialogue (Ctrl+2)",
            "content": (
                "====================================================================\n"
                "4. MULTI-SPEAKER CONVERSATIONAL DIALOGUE (CTRL+2)\n"
                "====================================================================\n\n"
                "Create natural multi-person podcasts, interviews, and audiobooks in a single track:\n\n"
                "STEP 1: WRITE OR LOAD A DIALOGUE SCRIPT (Alt+D)\n"
                "  * Format each line as:\n"
                "      SpeakerName: Text to speak [optional style instruction]\n"
                "  * Example:\n"
                "      Joe: Welcome back to our show! [cheerful and warm]\n"
                "      Jane: Thanks Joe! <short pause> Excited to be here. [calm and relaxed]\n"
                "  * Press Alt+I to insert an inline vocal tag at your cursor position.\n"
                "  * Or press Alt+L to load the Podcast Template, or Alt+N for the Interview Template.\n\n"
                "STEP 2: ASSIGN VOICES TO EACH SPEAKER (Alt+K)\n"
                "  * Press Alt+K ('Update Speakers') after editing speaker names in your script.\n"
                "  * Gemvox automatically creates a Voice dropdown for each detected speaker.\n\n"
                "STEP 3: GENERATE DIALOGUE (Ctrl+Enter / Alt+G)\n"
                "  * Press Ctrl+Enter to synthesize the entire conversation into one seamless WAV file."
            )
        },
        {
            "title": "5. Voice Design, Replication & Library (Ctrl+3, 4, 5)",
            "content": (
                "====================================================================\n"
                "5. VOICE DESIGN, VOICE REPLICATION & VOICE LIBRARY\n"
                "====================================================================\n\n"
                "A. VOICE DESIGN STUDIO (Ctrl+3) - CREATE VOICES FROM TEXT PROMPTS:\n"
                "  1. Enter a Voice Name (Alt+N), Gender (Alt+G), and Language Code (Alt+L).\n"
                "  2. In Persona Description Prompt (Alt+D), describe the voice's age, timbre, and accent\n"
                "     (e.g., 'A warm British astronomer in his 60s speaking with quiet wonder').\n"
                "  3. Press Alt+C ('Create Custom Voice'). Gemini generates a persistent Voice ID and sample audio.\n"
                "  4. The new voice is automatically added to your voice selectors across the app.\n\n"
                "B. VOICE REPLICATION (Ctrl+4) - CLONE A VOICE WITH CONSENT:\n"
                "  1. Enter a Voice Name (Alt+N) and select a 10-30s clean 24kHz mono Reference WAV (Alt+R / Alt+B).\n"
                "  2. Press Alt+C ('Copy Statement') to copy the mandatory consent phrase.\n"
                "  3. Select the Consent WAV recording (Alt+S / Alt+W) reciting that exact phrase.\n"
                "  4. Choose Stateful or Stateless mode (Alt+M) and press Alt+V ('Replicate Voice').\n\n"
                "C. VOICE LIBRARY & EXTENDED SEARCH (Ctrl+5):\n"
                "  * Browse all 30 built-in Studio Voices & your Custom Voices (Alt+B), or search online (Alt+X).\n"
                "  * Press Alt+U (or double-click any voice in the list) to Audition it immediately.\n"
                "  * Press Alt+Y ('Use Selected Voice in TTS') to send the selected voice directly to Single Speaker TTS.\n"
                "  * Press Alt+R ('Remove Custom Voice') to delete a custom voice from your saved list."
            )
        },
        {
            "title": "6. Live Document Reader, Gemini OCR & Document Q&A (Ctrl+6)",
            "content": (
                "====================================================================\n"
                "6. LIVE DOCUMENT READER, GEMINI OCR & DOCUMENT Q&A (CTRL+6)\n"
                "====================================================================\n\n"
                "Read long documents, scanned PDFs, and images live with instant playback and AI Q&A:\n\n"
                "A. LOADING DOCUMENTS, SCANNED PDFS & IMAGES:\n"
                "  1. Press Ctrl+6 to open the Live Document Reader tab.\n"
                "  2. Optional: Enter a PDF Page Range (e.g., '1-5' or '3') to load only specific pages.\n"
                "  3. Keep 'Enable Gemini OCR' checked to automatically transcribe scanned PDF pages "
                "(rendered via PySide6.QtPdf) and image files (.png, .jpg, .webp, .bmp, .tif, .tiff).\n"
                "  4. Press Alt+D (or Ctrl+O) to open a local file, or Alt+U (or Ctrl+G) for Google Docs / Web URLs.\n"
                "  5. Documents are automatically organized by Page and Paragraph for fast navigation.\n\n"
                "B. DUAL-ENGINE LIVE PLAYBACK (Alt+E):\n"
                "  * Gemini TTS Pre-fetch Queue (Recommended for books/study): Reads 100% verbatim while "
                "synthesizing upcoming paragraphs in the background so playback stays seamless.\n"
                "  * Gemini Live (Real-Time Streaming): Streams 24kHz PCM audio over WebSocket with "
                "ultra-low latency so speech begins almost immediately.\n\n"
                "C. LIVE NAVIGATION & AUDIO EXPORT:\n"
                "  * Alt+P               : Start Reading / Pause / Resume\n"
                "  * Alt+Q               : Stop reading immediately (prevents screen reader speech collision)\n"
                "  * Alt+Up / Alt+Down   : Jump to Previous / Next Paragraph\n"
                "  * Alt+PageUp / PageDn : Jump to Previous / Next Page\n"
                "  * Alt+R               : Focus Paragraph List (Arrow keys to browse, Enter to read from there)\n"
                "  * Alt+X               : Focus Current Page Text (read line-by-line with your screen reader)\n"
                "  * Ctrl+Shift+P        : Cycle live reading speed (0.75x, 1.0x, 1.25x, 1.5x, 2.0x)\n"
                "  * Ctrl+S / Alt+S      : Export Current Page or Entire Document to a 24kHz WAV file\n\n"
                "D. DOCUMENT Q&A (CHAT, SUMMARIZE & TRANSLATE):\n"
                "  * Scope (Alt+C)       : Choose 'Current Page' or 'Entire Document'.\n"
                "  * Ask Question (Alt+K): Type any question and press Enter (or Alt+J) to ask Gemini AI.\n"
                "  * Summarize (Alt+M)   : Generate a concise bullet-point summary.\n"
                "  * Translate (Alt+L)   : Translate the page or document into Thai, English, or any language.\n"
                "  * Read Answer (Alt+B) : Listen to the latest AI answer read aloud with Gemini TTS.\n"
                "  * Transcript (Alt+N)  : Review the full Q&A conversation history with your screen reader."
            )
        },
        {
            "title": "7. Complete Keyboard Shortcuts Reference",
            "content": (
                "====================================================================\n"
                "7. COMPLETE KEYBOARD SHORTCUTS REFERENCE (ZERO COLLISIONS)\n"
                "====================================================================\n\n"
                "TOP MENU BAR SHORTCUTS:\n"
                "  * Alt+F : File Menu           |  Alt+E : Edit Menu\n"
                "  * Alt+A : Audio Menu          |  Alt+T : Tabs Menu\n"
                "  * Alt+O : Tools Menu          |  Alt+H : Help Menu\n\n"
                "GLOBAL & STUDIO AUDIO PLAYER SHORTCUTS (WORK ANYWHERE):\n"
                "  * Ctrl+Enter          : Generate Speech / Dialogue / Voice Design\n"
                "  * Alt+P               : Play / Pause / Resume (or Live Read / Pause in Tab 6)\n"
                "  * Alt+Q               : Stop audio & reset (or Stop Live Reading in Tab 6)\n"
                "  * F7 / F8             : Rewind 5 Seconds (-5s) / Fast-Forward 5 Seconds (+5s)\n"
                "  * F9 / F10            : Volume Down (-10%) / Volume Up (+10%)\n"
                "  * Ctrl+L              : Toggle Loop Playback On / Off\n"
                "  * Ctrl+Shift+P        : Cycle Playback Speed (0.75x, 1.0x, 1.25x, 1.5x, 2.0x)\n"
                "  * Ctrl+S              : Save current audio as WAV (or Export Document Audio in Tab 6)\n"
                "  * Ctrl+O              : Open / Load document (or Image/PDF into Live Reader in Tab 6)\n"
                "  * Ctrl+G              : Open Google Docs link or Web URL into active tab\n"
                "  * Ctrl+Shift+S        : Save current text or dialogue script as .txt file\n"
                "  * Ctrl+H              : Open Recent Generations History dialog\n"
                "  * Ctrl+Shift+O        : Open Audio Output Folder in File Explorer\n"
                "  * Ctrl+T              : Announce Text & Script Statistics (words, chars, est. duration)\n"
                "  * Ctrl+I              : Announce Synthesis Progress & Remaining Time\n"
                "  * Ctrl+U              : Check for Updates & Direct Auto-Installer from GitHub\n"
                "  * Ctrl+1 .. Ctrl+7    : Switch directly to Tab 1 through Tab 7 (also Alt+1..7)\n"
                "  * Ctrl+Tab            : Switch to Next Tab (also Ctrl+PageDown)\n"
                "  * Ctrl+Shift+Tab      : Switch to Previous Tab (also Ctrl+PageUp)\n"
                "  * F1                  : Open this Systematic User Guide\n"
                "  * Alt+Shift+L         : Clear text field in active tab\n\n"
                "STANDARD WINDOWS TEXT EDITING SHORTCUTS:\n"
                "  * Ctrl+Z / Ctrl+Y     : Undo / Redo text edit\n"
                "  * Ctrl+X / Ctrl+C     : Cut / Copy selected text\n"
                "  * Ctrl+V / Ctrl+A     : Paste / Select All text\n"
                "  * Shift+F10 / AppsKey : Open accessible right-click context menu\n\n"
                "SINGLE-SPEAKER TAB (CTRL+1):\n"
                "  * Alt+X : Focus Text Input      |  Alt+I : Insert Vocal Tag at Cursor\n"
                "  * Alt+L : Clear Text            |  Alt+M : Select Model\n"
                "  * Alt+V : Select Voice          |  Alt+U : Audition Voice\n"
                "  * Alt+Y : Focus Style / Emotion |  Alt+B : Browse Style Presets\n"
                "  * Alt+C : Create Custom Style   |  Alt+G : Generate Speech\n\n"
                "MULTI-SPEAKER TAB (CTRL+2):\n"
                "  * Alt+D : Focus Dialogue Script |  Alt+I : Insert Vocal Tag at Cursor\n"
                "  * Alt+L : Load Podcast Template |  Alt+N : Load Interview Template\n"
                "  * Alt+K : Update Speakers       |  Alt+G : Generate Dialogue\n\n"
                "VOICE LIBRARY TAB (CTRL+5):\n"
                "  * Alt+S : Search Query          |  Alt+X : Search Online Library\n"
                "  * Alt+B : Show Built-in/Custom  |  Alt+V : Focus Voices List\n"
                "  * Alt+U : Audition Voice        |  Alt+Y : Use Selected Voice in TTS\n"
                "  * Alt+C : Copy Voice ID         |  Alt+R : Remove Custom Voice\n\n"
                "LIVE DOCUMENT READER TAB (CTRL+6):\n"
                "  * Alt+D : Open File / Image     |  Alt+U : Open URL / Google Docs\n"
                "  * Alt+E : Select Live Engine    |  Alt+V : Select Narrator Voice\n"
                "  * Alt+P : Play / Pause Reading  |  Alt+Q : Stop Reading\n"
                "  * Alt+Up / Alt+Down             : Previous / Next Paragraph\n"
                "  * Alt+PageUp / Alt+PageDown     : Previous / Next Page\n"
                "  * Alt+R : Focus Paragraph List  |  Alt+X : Focus Current Page Text\n"
                "  * Alt+S : Export Audio (WAV)    |  Alt+C : Select Q&A Scope (Page/Doc)\n"
                "  * Alt+K : Focus Question Box    |  Alt+J : Send Question to AI\n"
                "  * Alt+M : Summarize             |  Alt+L : Translate\n"
                "  * Alt+B : Read Answer Aloud     |  Alt+N : Focus Q&A Transcript\n\n"
                "SETTINGS TAB (CTRL+7):\n"
                "  * Alt+K : Focus API Key         |  Alt+C : Test API Connection\n"
                "  * Alt+G : Get API Key Online    |  Alt+D : Output Folder\n"
                "  * Alt+L : Interface Language    |  Alt+S : Save Settings"
            )
        }
    ],
    "th": [
        {
            "title": "1. เริ่มต้นใช้งาน การตั้งค่า และความปลอดภัย API Key",
            "content": (
                "====================================================================\n"
                "1. เริ่มต้นใช้งาน การตั้งค่า และความปลอดภัย API KEY (ทีละขั้นตอน)\n"
                "====================================================================\n\n"
                "ยินดีต้อนรับสู่ Gemvox Studio v1.2.3.1! ทำตาม 4 ขั้นตอนง่ายๆ เพื่อเริ่มต้นใช้งาน:\n\n"
                "ขั้นตอนที่ 1: การรับและตั้งค่ารหัส GEMINI API KEY\n"
                "  1. กด Ctrl+7 เพื่อเปิดแท็บ 'การตั้งค่า (Settings)'\n"
                "  2. กดปุ่ม Alt+G ('รับรหัส API Key') เพื่อเปิดเว็บ Google AI Studio บนเบราว์เซอร์ของคุณ\n"
                "  3. คัดลอก API Key มาวางลงในช่อง 'รหัส Gemini API Key (Alt+K)'\n"
                "     * สามารถติ๊ก 'แสดงคีย์' เพื่อตรวจดูชั่วคราวได้ (ระบบจะซ่อนอัตโนมัติใน 10 วินาทีเพื่อความปลอดภัย)\n"
                "  4. กดปุ่ม Alt+C ('ทดสอบการเชื่อมต่อ') เพื่อตรวจสอบว่าคีย์ใช้งานได้ปกติ\n"
                "  5. กดปุ่ม Alt+S ('บันทึกการตั้งค่า') โปรแกรมจะถามเพื่อรีสตาร์ทให้การตั้งค่ามีผลสมบูรณ์\n\n"
                "ความปลอดภัยและการจัดเก็บข้อมูล (v1.2.2+):\n"
                "  * API Key จะถูกเข้ารหัสผูกกับเครื่องด้วย Windows DPAPI และแยกเก็บในไฟล์ secrets.dat "
                "(แยกออกจาก config.json ทำให้แชร์ไฟล์ตั้งค่าได้อย่างปลอดภัย)\n"
                "  * หากตั้งค่าตัวแปรสภาพแวดล้อม GEMINI_API_KEY หรือไฟล์ .env ระบบจะใช้คีย์นั้นเป็นลำดับแรก\n"
                "  * ข้อมูลการตั้งค่าทั้งหมดจะถูกเก็บไว้ถาวร เมื่ออัปเดตเวอร์ชันใหม่ไม่ต้องตั้งค่าซ้ำ\n\n"
                "ขั้นตอนที่ 2: การเลือกภาษาและค่าเริ่มต้นของโปรแกรม\n"
                "  * ในหน้าการตั้งค่า (Ctrl+7) กด Alt+L เพื่อเลือกภาษาของโปรแกรมระหว่าง English (ค่าเริ่มต้น) หรือ ไทย (Thai)\n"
                "  * เลือกโมเดลเริ่มต้นและเสียงพูดเริ่มต้นที่คุณชื่นชอบ\n\n"
                "ขั้นตอนที่ 3: สังเคราะห์เสียงพูด หรืออ่านเอกสารสด\n"
                "  * กด Ctrl+1 ('สังเคราะห์เสียงพูดเดี่ยว') พิมพ์ข้อความ (Alt+X) แล้วกด Ctrl+Enter เพื่อสร้างเสียง\n"
                "  * ระหว่างสร้างเสียง กด Ctrl+I ได้ตลอดเวลาเพื่อฟังความคืบหน้าและเวลาที่เหลือโดยประมาณ\n"
                "  * หรือกด Ctrl+6 ('อ่านเอกสารสด Live Reader') เพื่อเปิด PDF/DOCX/รูปภาพแล้วฟังสดได้ทันที!\n\n"
                "ขั้นตอนที่ 4: การเล่นและบันทึกไฟล์เสียง WAV\n"
                "  * กด Alt+P เพื่อ เล่น / พักชั่วคราว (Play/Pause) หรือกด Alt+Q เพื่อหยุดและรีเซ็ตเวลาเป็น 00:00\n"
                "  * กด F7 / F8 เพื่อกรอกลับ/กรอไปข้างหน้า 5 วินาที และกด F9 / F10 เพื่อลด/เพิ่มระดับเสียง\n"
                "  * กด Ctrl+S เพื่อบันทึกไฟล์เสียง WAV (24kHz) เก็บไว้ในโฟลเดอร์ที่ต้องการ"
            )
        },
        {
            "title": "2. การสลับแท็บและการทำงานร่วมกับ Screen Reader",
            "content": (
                "====================================================================\n"
                "2. การสลับแท็บและการทำงานร่วมกับ SCREEN READER\n"
                "====================================================================\n\n"
                "Gemvox ออกแบบให้ปราศจาก Unlabeled Control 100% เพื่อความรวดเร็วในการใช้งาน:\n\n"
                "การส่งเสียงพูดตรงเข้า ACTIVE SCREEN READER:\n"
                "  * ทุกข้อความแจ้งเตือนสถานะจะถูกส่งตรงไปยัง Screen Reader ที่เปิดใช้งานอยู่โดยตรง "
                "(เช่น NVDA ผ่าน nvdaControllerClient32/64.dll ที่แนบมากับโปรแกรม, JAWS ผ่าน COM API, ZDSR ฯลฯ)\n"
                "  * ตัดการทำงานของ SAPI 5 ออกทั้งหมด ทำให้ไม่มีเสียงพูดซ้อนทับหรือตีกัน\n\n"
                "ระบบล็อกโฟกัสบนหัวแท็บ (TAB CONTROL FOCUS LOCK):\n"
                "  1. กด Ctrl+1 ถึง Ctrl+7 (หรือ Alt+1 ถึง Alt+7) เพื่อสลับไปยังแท็บที่ 1 ถึง 7 ได้ทันที (หรือกด Alt+T เพื่อเปิดเมนูแท็บ)\n"
                "     * แท็บ 1 (Ctrl+1): สังเคราะห์เสียงพูดเดี่ยว\n"
                "     * แท็บ 2 (Ctrl+2): บทสนทนาหลายผู้พูด\n"
                "     * แท็บ 3 (Ctrl+3): ออกแบบเสียงใหม่\n"
                "     * แท็บ 4 (Ctrl+4): โคลนนิ่งเสียงพูด\n"
                "     * แท็บ 5 (Ctrl+5): คลังเสียงและค้นหา\n"
                "     * แท็บ 6 (Ctrl+6): อ่านเอกสารสด (Live Reader)\n"
                "     * แท็บ 7 (Ctrl+7): การตั้งค่าและ API Key\n"
                "  2. หรือกด Ctrl+Tab (แท็บถัดไป) และ Ctrl+Shift+Tab (แท็บก่อนหน้า)\n"
                "  3. เมื่อสลับแท็บ โฟกัสจะถูกล็อกไว้ที่หัวแท็บ (Tab Control) ก่อนเสมอ ไม่กระโดดเข้าข้างในเอง\n"
                "  4. คุณสามารถกดลูกศรซ้าย/ขวาเพื่อสำรวจชื่อแท็บ และเมื่อต้องการเข้าใช้งานจึงค่อยกดปุ่ม Tab (หรือกดคีย์ลัดของคอนโทรล เช่น Alt+X ได้ทันที)\n\n"
                "ช่องพิมพ์ข้อความ NATIVE, การคืนค่าโฟกัส และความคืบหน้า:\n"
                "  * ช่องพิมพ์ข้อความหลายบรรทัดใช้ Win32 RICHEDIT50W เพื่อให้ Screen Reader อ่านบรรทัดว่าง (blank) และเลื่อนเคอร์เซอร์ได้แม่นยำ\n"
                "  * เมื่อสลับหน้าต่างไปโปรแกรมอื่น (Alt+Tab) แล้วกลับมา หรือหลังปิดหน้าต่างย่อย โปรแกรมจะคืนค่าโฟกัสให้ QAccessible/Win32 อัตโนมัติ\n"
                "  * ระหว่างสังเคราะห์เสียง ระบบจะประกาศช่วงเริ่มต้น, 50% และเมื่อเสร็จสมบูรณ์ โดยไม่ขัดจังหวะการเลื่อนหน้าจอ (กด Ctrl+I เพื่อเช็กสถานะได้เองตลอดเวลา)"
            )
        },
        {
            "title": "3. สังเคราะห์เสียงเดี่ยว อารมณ์เสียง และแท็กเสียง (Ctrl+1)",
            "content": (
                "====================================================================\n"
                "3. สังเคราะห์เสียงเดี่ยว อารมณ์เสียง และแท็กเสียง (CTRL+1)\n"
                "====================================================================\n\n"
                "ลำดับขั้นตอนการใช้งานอย่างละเอียด:\n"
                "  1. ช่องพิมพ์ข้อความ (Alt+X): พิมพ์หรือวางบทพูดที่ต้องการให้อ่านตามตัวอักษร\n"
                "  2. แทรกแท็กเสียงธรรมชาติ (Alt+I): เปิดหน้าต่างเลือก Vocal Tag\n"
                "     * กดลูกศรขึ้น/ลง เพื่อเลือกแท็ก เช่น <short pause> (หยุดสั้นๆ), <long pause> (หยุดยาว),\n"
                "       <sigh> (ถอนหายใจ), <laugh> (หัวเราะ), <whisper> (กระซิบ), หรือ <yawn> (หาว)\n"
                "     * กด Enter เพื่อแทรกแท็กลงตรงตำแหน่งเคอร์เซอร์เดิมอย่างแม่นยำ 100%\n"
                "  3. เลือกโมเดล (Alt+M) และเสียงพูด (Alt+V):\n"
                "     * เลือกโมเดล Gemini 2.5 Flash, 3.1 Flash, 2.5 Pro หรือ 3.8 Flash TTS\n"
                "     * กดปุ่ม Alt+U ('ทดลองฟังเสียง') เพื่อฟังตัวอย่างเสียงที่เลือกอยู่\n"
                "  4. กำหนดอารมณ์ / สไตล์การพูด (Alt+Y):\n"
                "     * พิมพ์คำสั่งอารมณ์ได้อิสระ หรือกด Alt+B ('เลือกสไตล์') เพื่อเลือกจากรายการพรีเซ็ต\n"
                "     * กด Alt+C ('สร้างสไตล์ส่วนตัว') เพื่อบันทึกสไตล์ที่ใช้บ่อยเก็บไว้ใช้ซ้ำโดยไม่ต้องพิมพ์ใหม่\n"
                "  5. กด Ctrl+T เพื่อฟังสถิติข้อความ (จำนวนคำ ตัวอักษร และเวลาพูดโดยประมาณ)\n"
                "  6. สังเคราะห์เสียง (Ctrl+Enter / Alt+G): ประมวลผลและเล่นเสียงอัตโนมัติ\n\n"
                "การนำเข้าไฟล์เอกสารและลิงก์ GOOGLE DOCS:\n"
                "  * กด Ctrl+O (ไฟล์ -> เปิดไฟล์เอกสาร / สคริปต์...) เพื่อดึงข้อความจากไฟล์ .txt, .md, .script, .docx (Word), .pdf และ .html/.htm\n"
                "  * กด Ctrl+G (ไฟล์ -> เปิดลิงก์ Google Docs / เว็บเพจ...) เพื่อดึงข้อความจากลิงก์ Google Docs หรือหน้าเว็บ\n"
                "  * หมายเหตุสำหรับ Google Docs: เอกสารต้องตั้งค่าแชร์เป็น 'ทุกคนที่มีลิงก์สามารถอ่านได้' (Anyone with the link -> Viewer) หากไฟล์ถูกปิดกั้นสิทธิ์ โปรแกรมจะแจ้งเตือนพร้อมคำแนะนำการเปิดสิทธิ์ให้ทันที"
            )
        },
        {
            "title": "4. การสร้างบทสนทนาหลายผู้พูด (Ctrl+2)",
            "content": (
                "====================================================================\n"
                "4. การสร้างบทสนทนาหลายผู้พูด (MULTI-SPEAKER DIALOGUE - CTRL+2)\n"
                "====================================================================\n\n"
                "สร้างพอดแคสต์ รายการสัมภาษณ์ หรือละครเสียงที่มีผู้พูดโต้ตอบกันหลายคนในไฟล์เดียว:\n\n"
                "ขั้นตอนที่ 1: เขียนหรือโหลดสคริปต์บทสนทนา (Alt+D)\n"
                "  * พิมพ์แต่ละบรรทัดในรูปแบบ:\n"
                "      ชื่อผู้พูด: ข้อความที่ต้องการให้พูด [อารมณ์เสียงเพิ่มเติม]\n"
                "  * ตัวอย่าง:\n"
                "      Joe: ยินดีต้อนรับทุกท่านเข้าสู่พอดแคสต์ของเราครับ! [cheerful and warm]\n"
                "      Jane: ขอบคุณค่ะคุณโจ <short pause> วันนี้เรามีเรื่องน่าตื่นเต้นมาคุยกันค่ะ [calm]\n"
                "  * กด Alt+I เพื่อแทรกแท็กเสียงธรรมชาติลงในตำแหน่งเคอร์เซอร์\n"
                "  * หรือกด Alt+L เพื่อโหลดเทมเพลตพอดแคสต์ และ Alt+N เพื่อโหลดเทมเพลตสัมภาษณ์\n\n"
                "ขั้นตอนที่ 2: จับคู่เสียงให้ผู้พูดแต่ละคน (Alt+K)\n"
                "  * เมื่อพิมพ์สคริปต์เสร็จ กดปุ่ม Alt+K ('อัปเดตรายชื่อผู้พูด')\n"
                "  * โปรแกรมจะสร้างช่องเลือกเสียง (Dropdown) แยกตามรายชื่อตัวละครในสคริปต์ให้อัตโนมัติ\n\n"
                "ขั้นตอนที่ 3: สังเคราะห์บทสนทนา (Ctrl+Enter / Alt+G)\n"
                "  * กด Ctrl+Enter เพื่อรวมเสียงสนทนาของทุกตัวละครออกมาเป็นไฟล์ WAV ไฟล์เดียวอย่างเป็นธรรมชาติ"
            )
        },
        {
            "title": "5. ออกแบบเสียงใหม่ โคลนเสียง และคลังเสียง (Ctrl+3, 4, 5)",
            "content": (
                "====================================================================\n"
                "5. ออกแบบเสียงใหม่ • โคลนนิ่งเสียงพูด • คลังเสียงสตูดิโอ\n"
                "====================================================================\n\n"
                "ก. ออกแบบเสียงใหม่จากคำบรรยาย (Voice Design Studio - Ctrl+3):\n"
                "  1. ตั้งชื่อเสียงพูด (Alt+N) เลือกเพศ (Alt+G) และรหัสภาษา (Alt+L)\n"
                "  2. พิมพ์คำบรรยายบุคลิกเสียงในช่อง Prompt (Alt+D) เช่น อายุ โทนเสียง สำเนียงการพูด\n"
                "  3. กดปุ่ม Alt+C ('สร้างเสียงพูดใหม่') ระบบจะสร้างรหัส Voice ID ถาวรพร้อมเสียงตัวอย่าง\n"
                "  4. เสียงที่สร้างเสร็จจะถูกซิงค์เข้าสู่รายการเลือกเสียงในทุกแท็บทันทีโดยไม่ต้องรีสตาร์ทโปรแกรม\n\n"
                "ข. โคลนนิ่งเสียงพูด (Voice Replication - Ctrl+4):\n"
                "  1. ตั้งชื่อเสียง (Alt+N) และเลือกไฟล์เสียงอ้างอิง WAV 24kHz ความยาว 10-30 วินาที (Alt+R / Alt+B)\n"
                "  2. กดปุ่ม Alt+C ('คัดลอกประโยค') เพื่อดูประโยคยืนยันสิทธิ์มาตรฐาน\n"
                "  3. เลือกไฟล์เสียง WAV ที่เจ้าของเสียงอ่านประโยคยืนยันสิทธิ์นั้น (Alt+S / Alt+W)\n"
                "  4. เลือกโหมดการจัดเก็บ (Alt+M) แล้วกดปุ่ม Alt+V ('โคลนนิ่งเสียงพูด')\n\n"
                "ค. คลังเสียงและการค้นหาออนไลน์ (Voice Library - Ctrl+5):\n"
                "  * แสดงรายชื่อเสียงสตูดิโอและเสียงส่วนตัว (Alt+B) หรือค้นหาจากคลังออนไลน์ (Alt+X)\n"
                "  * กดปุ่ม Alt+U (หรือกดดับเบิลคลิก) เพื่อทดลองฟังเสียงตัวอย่างได้ทันที\n"
                "  * กดปุ่ม Alt+Y ('ใช้เสียงนี้ในหน้าพูดเดี่ยว') เพื่อส่งเสียงที่เลือกไปตั้งใช้งานในแท็บที่ 1 ทันที\n"
                "  * กดปุ่ม Alt+R ('ลบเสียงส่วนตัว') เพื่อลบเสียงที่สร้างไว้เองออกจากรายการ"
            )
        },
        {
            "title": "6. อ่านเอกสารสด Live Document Reader, OCR และถาม-ตอบ (Ctrl+6)",
            "content": (
                "====================================================================\n"
                "6. อ่านเอกสารสด LIVE DOCUMENT READER, GEMINI OCR และถาม-ตอบ (CTRL+6)\n"
                "====================================================================\n\n"
                "อ่านเอกสารยาว ไฟล์ PDF สแกน และรูปภาพแบบสดๆ พร้อมนำทางแยกหน้า-ย่อหน้าและแชทถาม AI:\n\n"
                "ก. การเปิดเอกสาร, PDF สแกน และรูปภาพ (พร้อม GEMINI OCR):\n"
                "  1. กด Ctrl+6 เพื่อเปิดแท็บ 'อ่านเอกสารสด (Live Reader)'\n"
                "  2. สามารถกรอกช่วงหน้า PDF (เช่น '1-5' หรือ '3') ก่อนเปิดไฟล์ได้ หรือเว้นว่างเพื่อโหลดทุกหน้า\n"
                "  3. เปิดติ๊ก 'เปิดใช้ Gemini OCR' ไว้เพื่อให้ระบบแปลงหน้า PDF สแกน (เรนเดอร์ผ่าน PySide6.QtPdf) "
                "และไฟล์รูปภาพ (.png, .jpg, .webp, .bmp, .tif, .tiff) เป็นข้อความอัตโนมัติ\n"
                "  4. กด Alt+D (หรือ Ctrl+O) เพื่อเปิดไฟล์จากเครื่อง หรือ Alt+U (หรือ Ctrl+G) เพื่อเปิด Google Docs / เว็บเพจ\n"
                "  5. ระบบจะแยกเนื้อหาเป็นหน้า (Page) และย่อหน้า (Paragraph) ให้อัตโนมัติ\n\n"
                "ข. ระบบอ่านสด DUAL-ENGINE LIVE PLAYBACK (Alt+E):\n"
                "  * Gemini TTS Pre-fetch Queue (แนะนำสำหรับอ่านหนังสือ/เอกสารจริงจัง): อ่านตรงตัวอักษร 100% "
                "พร้อมสังเคราะห์ย่อหน้าถัดไปล่วงหน้าไว้เบื้องหลัง ทำให้ฟังต่อเนื่องไม่สะดุด\n"
                "  * Gemini Live (สตรีมเสียงสดความหน่วงต่ำ): สตรีมเสียง PCM 24kHz ผ่าน WebSocket โดยตรง "
                "เสียงเริ่มอ่านเกือบจะทันทีหลังสั่งเล่น\n\n"
                "ค. คีย์ลัดควบคุมสดและส่งออกไฟล์เสียง WAV:\n"
                "  * Alt+P               : เริ่มอ่านสด / พัก / อ่านต่อ (Play / Pause / Resume)\n"
                "  * Alt+Q               : หยุดอ่านทันที (ไม่ให้เสียงตีกับ Screen Reader)\n"
                "  * Alt+Up / Alt+Down   : ข้ามไปย่อหน้าก่อนหน้า / ย่อหน้าถัดไป\n"
                "  * Alt+PageUp / PageDn : ข้ามไปหน้าก่อนหน้า / หน้าถัดไป\n"
                "  * Alt+R               : โฟกัสรายการย่อหน้าในหน้าปัจจุบัน (ใช้ลูกศรเลื่อนแล้วกด Enter เพื่อเริ่มอ่านจากย่อหน้านั้น)\n"
                "  * Alt+X               : โฟกัสเนื้อหาหน้าปัจจุบัน (ใช้อ่านทีละบรรทัดด้วย NVDA/JAWS)\n"
                "  * Ctrl+Shift+P        : สลับความเร็วการอ่านสด (0.75x, 1.0x, 1.25x, 1.5x, 2.0x)\n"
                "  * Ctrl+S / Alt+S      : ส่งออกเป็นไฟล์เสียง WAV (เลือกได้ทั้งเฉพาะหน้าปัจจุบัน หรือทั้งเอกสาร)\n\n"
                "ง. ช่องถาม-ตอบเอกสาร (DOCUMENT Q&A / สรุป / แปล):\n"
                "  * เลือกขอบเขต (Alt+C)  : เลือกว่าจะให้ AI อ้างอิง 'เฉพาะหน้าปัจจุบัน' หรือ 'ทั้งเอกสาร'\n"
                "  * ถามคำถาม (Alt+K)    : พิมพ์คำถามแล้วกด Enter (หรือ Alt+J) เพื่อส่งให้ Gemini AI ตอบ\n"
                "  * สรุปเนื้อหา (Alt+M)  : ให้ AI สรุปใจความสำคัญเป็นข้อๆ อย่างกระชับ\n"
                "  * แปลภาษา (Alt+L)     : แปลเนื้อหาหน้าปัจจุบันหรือทั้งเอกสารเป็นไทย อังกฤษ หรือภาษาอื่น\n"
                "  * อ่านคำตอบ (Alt+B)   : ฟังเสียงอ่านคำตอบล่าสุดจาก AI ด้วย Gemini TTS\n"
                "  * ประวัติแชท (Alt+N)   : โฟกัสช่องประวัติการถาม-ตอบเพื่อทบทวนด้วย Screen Reader"
            )
        },
        {
            "title": "7. ตารางสรุปคีย์ลัดทั้งหมด (Keyboard Shortcuts)",
            "content": (
                "====================================================================\n"
                "7. ตารางสรุปคีย์ลัดทั้งหมด (ไร้การชนกับเมนูบาร์ 100%)\n"
                "====================================================================\n\n"
                "คีย์ลัดเมนูบาร์ด้านบน (TOP MENU BAR):\n"
                "  * Alt+F : เมนูไฟล์ (File)        |  Alt+E : เมนูแก้ไข (Edit)\n"
                "  * Alt+A : เมนูเสียง (Audio)      |  Alt+T : เมนูแท็บ (Tabs)\n"
                "  * Alt+O : เมนูเครื่องมือ (Tools)  |  Alt+H : เมนูช่วยเหลือ (Help)\n\n"
                "คีย์ลัดระดับ GLOBAL & เครื่องเล่นเสียงสตูดิโอ (กดใช้งานได้จากทุกหน้า):\n"
                "  * Ctrl+Enter          : สั่งสังเคราะห์เสียงพูด / บทสนทนา / ออกแบบเสียง\n"
                "  * Alt+P               : เล่น / พัก / เล่นต่อ (หรือ อ่านสด / พัก ในแท็บ 6)\n"
                "  * Alt+Q               : หยุดเสียงและรีเซ็ต (หรือ หยุดอ่านสด ในแท็บ 6)\n"
                "  * F7 / F8             : กรอกลับ 5 วินาที (-5s) / กรอไปข้างหน้า 5 วินาที (+5s)\n"
                "  * F9 / F10            : ลดระดับเสียง (-10%) / เพิ่มระดับเสียง (+10%)\n"
                "  * Ctrl+L              : เปิด/ปิดโหมดเล่นวนซ้ำ (Loop Playback)\n"
                "  * Ctrl+Shift+P        : สลับความเร็วการเล่นเสียง (0.75x, 1.0x, 1.25x, 1.5x, 2.0x)\n"
                "  * Ctrl+S              : บันทึกไฟล์เสียง WAV (หรือ ส่งออกเสียงเอกสาร ในแท็บ 6)\n"
                "  * Ctrl+O              : เปิดไฟล์เอกสาร / สคริปต์ (หรือ ไฟล์/รูปภาพ ในแท็บ 6)\n"
                "  * Ctrl+G              : เปิดลิงก์ Google Docs หรือเว็บเพจเข้าสู่แท็บปัจจุบัน\n"
                "  * Ctrl+Shift+S        : บันทึกข้อความหรือสคริปต์บทสนทนาเป็นไฟล์ .txt\n"
                "  * Ctrl+H              : เปิดหน้าต่างประวัติไฟล์เสียงที่สร้างล่าสุด (History)\n"
                "  * Ctrl+Shift+O        : เปิดโฟลเดอร์เก็บไฟล์เสียง (Output Folder) ใน File Explorer\n"
                "  * Ctrl+T              : อ่านสถิติข้อความ (จำนวนคำ ตัวอักษร และเวลาพูดโดยประมาณ)\n"
                "  * Ctrl+I              : ตรวจสอบความคืบหน้าและเวลาที่เหลือของการสร้างเสียง\n"
                "  * Ctrl+U              : ตรวจสอบและอัปเดตโปรแกรมอัตโนมัติโดยตรงจาก GitHub\n"
                "  * Ctrl+1 ถึง Ctrl+7    : สลับไปยังแท็บที่ 1 ถึง 7 โดยตรง (หรือกด Alt+1 ถึง 7)\n"
                "  * Ctrl+Tab            : เลื่อนไปแท็บถัดไป (หรือ Ctrl+PageDown)\n"
                "  * Ctrl+Shift+Tab      : เลื่อนไปแท็บก่อนหน้า (หรือ Ctrl+PageUp)\n"
                "  * F1                  : เปิดหน้าต่างคู่มือการใช้งานอย่างเป็นระบบนี้\n"
                "  * Alt+Shift+L         : ล้างข้อความในช่องพิมพ์ของแท็บปัจจุบัน\n\n"
                "คีย์ลัดจัดการข้อความมาตรฐาน WINDOWS:\n"
                "  * Ctrl+Z / Ctrl+Y     : เลิกทำ (Undo) / ทำซ้ำ (Redo)\n"
                "  * Ctrl+X / Ctrl+C     : ตัด (Cut) / คัดลอก (Copy)\n"
                "  * Ctrl+V / Ctrl+A     : วาง (Paste) / เลือกทั้งหมด (Select All)\n"
                "  * Shift+F10 / AppsKey : เปิดเมนูบริบท (Context Menu)\n\n"
                "คีย์ลัดในแท็บสังเคราะห์เสียงเดี่ยว (CTRL+1):\n"
                "  * Alt+X : ช่องพิมพ์ข้อความ      |  Alt+I : แทรกแท็กเสียงตรงเคอร์เซอร์\n"
                "  * Alt+L : ล้างข้อความ          |  Alt+M : เลือกโมเดล\n"
                "  * Alt+V : เลือกเสียงพูด         |  Alt+U : ทดลองฟังเสียง\n"
                "  * Alt+Y : ช่องกำหนดอารมณ์/สไตล์ |  Alt+B : เลือกพรีเซ็ตสไตล์\n"
                "  * Alt+C : สร้างสไตล์ส่วนตัว     |  Alt+G : สังเคราะห์เสียงพูด\n\n"
                "คีย์ลัดในแท็บบทสนทนาหลายผู้พูด (CTRL+2):\n"
                "  * Alt+D : ช่องสคริปต์บทสนทนา   |  Alt+I : แทรกแท็กเสียงตรงเคอร์เซอร์\n"
                "  * Alt+L : โหลดเทมเพลตพอดแคสต์  |  Alt+N : โหลดเทมเพลตสัมภาษณ์\n"
                "  * Alt+K : อัปเดตรายชื่อผู้พูด     |  Alt+G : สังเคราะห์บทสนทนา\n\n"
                "คีย์ลัดในแท็บคลังเสียงและค้นหา (CTRL+5):\n"
                "  * Alt+S : ช่องคำค้นหา          |  Alt+X : ค้นหาคลังเสียงออนไลน์\n"
                "  * Alt+B : แสดงเสียงในตัว/ส่วนตัว |  Alt+V : รายชื่อเสียงพูด\n"
                "  * Alt+U : ทดลองฟังเสียง        |  Alt+Y : ใช้เสียงนี้ในหน้าพูดเดี่ยว\n"
                "  * Alt+C : คัดลอกรหัสเสียง       |  Alt+R : ลบเสียงส่วนตัว\n\n"
                "คีย์ลัดในแท็บอ่านเอกสารสด LIVE DOCUMENT READER (CTRL+6):\n"
                "  * Alt+D : เปิดไฟล์ / รูปภาพ      |  Alt+U : เปิดลิงก์ URL / Google Docs\n"
                "  * Alt+E : เลือกเอนจินอ่านสด     |  Alt+V : เลือกเสียงผู้อ่าน\n"
                "  * Alt+P : เริ่มอ่านสด / พัก      |  Alt+Q : หยุดอ่านสด\n"
                "  * Alt+Up / Alt+Down             : ย่อหน้าก่อนหน้า / ย่อหน้าถัดไป\n"
                "  * Alt+PageUp / Alt+PageDown     : หน้าก่อนหน้า / หน้าถัดไป\n"
                "  * Alt+R : รายการย่อหน้า         |  Alt+X : เนื้อหาหน้าปัจจุบัน\n"
                "  * Alt+S : ส่งออกเสียง WAV      |  Alt+C : เลือกขอบเขต Q&A (หน้า/ทั้งเอกสาร)\n"
                "  * Alt+K : ช่องพิมพ์คำถาม        |  Alt+J : ส่งคำถามให้ AI\n"
                "  * Alt+M : สรุปเนื้อหา           |  Alt+L : แปลภาษา\n"
                "  * Alt+B : อ่านคำตอบออกเสียง     |  Alt+N : ประวัติการถาม-ตอบ\n\n"
                "คีย์ลัดในแท็บการตั้งค่า (CTRL+7):\n"
                "  * Alt+K : ช่องใส่ API Key      |  Alt+C : ทดสอบการเชื่อมต่อ\n"
                "  * Alt+G : รับรหัส API Key      |  Alt+D : โฟลเดอร์บันทึกเสียง\n"
                "  * Alt+L : เลือกภาษาโปรแกรม     |  Alt+S : บันทึกการตั้งค่า"
            )
        }
    ]
}
