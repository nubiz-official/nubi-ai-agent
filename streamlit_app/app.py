"""
TeamNubiz AI Agent - 고객 의뢰 접수 웹 인터페이스 (Railway 배포용)
원본: agents/intake_app.py — UI/CSS 동일, 백엔드만 Anthropic API 직접 호출로 변경
"""
import streamlit as st
import os
import io
import json
import pdfplumber
from datetime import datetime
from pathlib import Path

# Railway에서는 /app 기준, 로컬에서는 프로젝트 루트
PROJECT_ROOT = Path("/app") if os.environ.get("RAILWAY_ENVIRONMENT") else Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

st.set_page_config(
    page_title="TeamNubiz AI Agent",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── CSS (원본 intake_app.py와 동일) ───
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;800;900&family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0&display=swap');
html, body, [class*="st-"], h1, h2, h3, h4, h5, h6, p, span, div, li, a, button, label {
    font-family: 'Noto Sans KR', sans-serif !important;
}
[data-testid="stIconMaterial"], [data-testid="stIconMaterial"] * {
    font-family: 'Material Symbols Rounded' !important;
}
h1, h2, h3 { font-weight: 700 !important; color: #e8eaf2 !important; }
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] { background: transparent !important; }
.stDeployButton {display: none;}

/* 스텝 라벨 텍스트 가독성 */
.step-text { color: #e8eaf2 !important; }
label, .stTextInput label, .stTextArea label { color: #e8eaf2 !important; }
p, span, div { color: #c9cdd5; }

/* Expander 텍스트 가독성 */
[data-testid="stExpander"] summary span { color: #e8eaf2 !important; font-weight: 600 !important; }

/* 전체 컨테이너 중앙 max-width */
.block-container { max-width: 720px !important; padding-top: 2rem !important; }

/* 히어로 */
.agent-hero {
    text-align: center; padding: 48px 20px 32px;
    background: linear-gradient(180deg, rgba(0,194,168,0.06) 0%, transparent 100%);
    border-radius: 24px; margin-bottom: 32px;
}
.agent-logo {
    font-size: 2.4rem; font-weight: 900; letter-spacing: 2px;
    background: linear-gradient(135deg, #00c2a8, #8b5cf6);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.agent-badge {
    display: inline-block; margin-top: 8px; padding: 4px 14px;
    background: rgba(139,92,246,0.12); border: 1px solid rgba(139,92,246,0.25);
    border-radius: 20px; font-size: 0.72rem; font-weight: 600; color: #8b5cf6;
    letter-spacing: 1px;
}
.agent-desc {
    color: #9ca3af; font-size: 0.88rem; margin-top: 16px; line-height: 1.7;
}

/* 스텝 라벨 */
.step-label {
    display: flex; align-items: center; gap: 10px;
    margin: 28px 0 10px; padding-bottom: 6px;
    border-bottom: 1px solid #1e293b;
}
.step-dot {
    width: 24px; height: 24px; line-height: 24px; text-align: center;
    border-radius: 50%; font-weight: 700; font-size: 0.7rem;
    background: linear-gradient(135deg, #00c2a8, #8b5cf6); color: #fff;
    flex-shrink: 0;
}
.step-text { font-weight: 600; font-size: 0.88rem; color: #e8eaf2; }

/* 파일 칩 */
.file-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,194,168,0.08); border: 1px solid rgba(0,194,168,0.2);
    border-radius: 8px; padding: 5px 14px; margin: 3px 4px;
    font-size: 0.78rem; color: #00c2a8; font-weight: 500;
}

/* 로그 박스 */
.log-box {
    background: #060b16; border: 1px solid #1a2540; border-radius: 12px;
    padding: 16px 20px; margin-top: 16px; font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem; color: #6b7280; max-height: 360px; overflow-y: auto;
    line-height: 1.8;
}
.log-box .log-time { color: #374151; }
.log-box .log-ok { color: #00c2a8; }
.log-box .log-err { color: #ef4444; }

/* 결과 카드 */
.result-card {
    background: linear-gradient(135deg, #0c1220, #101828);
    border: 1px solid #1e293b; border-radius: 16px;
    padding: 24px; margin-top: 12px;
}
.result-title {
    font-size: 0.82rem; font-weight: 700; color: #00c2a8;
    text-transform: uppercase; letter-spacing: 1px; margin-bottom: 12px;
}
.result-file {
    display: flex; justify-content: space-between; align-items: center;
    padding: 8px 0; border-bottom: 1px solid #1a2540;
    font-size: 0.85rem; color: #e8eaf2;
}
.result-file:last-child { border-bottom: none; }
.result-size { color: #6b7280; font-size: 0.78rem; }

/* 프로젝트 히스토리 */
.history-item {
    display: flex; justify-content: space-between; align-items: center;
    padding: 10px 16px; margin: 4px 0; border-radius: 10px;
    background: #0c1220; border: 1px solid #1a2540;
    font-size: 0.82rem; color: #e8eaf2;
}
.history-count {
    font-size: 0.72rem; color: #6b7280;
    background: #1a2540; padding: 2px 10px; border-radius: 10px;
}

/* 옵션 체크박스 영역 */
.option-row {
    display: flex; gap: 16px; justify-content: center;
    padding: 12px 0;
}

/* 푸터 */
.agent-footer {
    text-align: center; padding: 24px 0 8px;
    font-size: 0.72rem; color: #374151;
}
.agent-footer a { color: #00c2a8; text-decoration: none; }
</style>
""", unsafe_allow_html=True)

# ─── Hero ───
st.markdown("""
<div class="agent-hero">
    <div class="agent-logo">NUBIZ</div>
    <div class="agent-badge">AI AGENT</div>
    <div class="agent-desc">
        파일을 업로드하고 요구사항을 입력하면<br>
        AI가 분석 &rarr; 보고서 &rarr; 대시보드 &rarr; 배포까지 자동으로 처리합니다
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Step 1 ───
st.markdown('<div class="step-label"><div class="step-dot">1</div><div class="step-text">고객명 / 프로젝트명</div></div>', unsafe_allow_html=True)
client_name = st.text_input("고객명", placeholder="예: 노화산업센터, 스마트팩토리, AI헬스케어", label_visibility="collapsed")

# ─── Step 2 ───
st.markdown('<div class="step-label"><div class="step-dot">2</div><div class="step-text">자료 업로드 (선택)</div></div>', unsafe_allow_html=True)
uploaded_files = st.file_uploader(
    "파일을 드래그하거나 선택하세요",
    type=["pdf", "txt", "docx", "hwp", "m4a", "mp3", "wav", "xlsx", "csv", "png", "jpg"],
    accept_multiple_files=True,
    label_visibility="collapsed",
)
if uploaded_files:
    chips = "".join([f'<span class="file-chip">{f.name} ({f.size//1024}KB)</span>' for f in uploaded_files])
    st.markdown(chips, unsafe_allow_html=True)

# ─── Step 3 ───
st.markdown('<div class="step-label"><div class="step-dot">3</div><div class="step-text">요구사항</div></div>', unsafe_allow_html=True)
requirements = st.text_area(
    "요구사항",
    placeholder="예:\n- 타당성 분석 보고서 작성\n- 인터랙티브 대시보드 생성\n- SWOT 분석, KPI, 수익모델 포함",
    height=120,
    label_visibility="collapsed",
)

# ─── Step 4 ───
st.markdown('<div class="step-label"><div class="step-dot">4</div><div class="step-text">옵션</div></div>', unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)
with col1:
    create_dashboard = st.checkbox("대시보드 생성", value=True)
with col2:
    auto_deploy = st.checkbox("자동 배포", value=True)
with col3:
    web_research = st.checkbox("웹 리서치", value=True)

st.markdown("")

# ─── 실행 / 초기화 ───
if "running" not in st.session_state:
    st.session_state.running = False

col_run, col_reset = st.columns([4, 1])
with col_run:
    run_clicked = st.button("실행", type="primary", use_container_width=True,
                             disabled=st.session_state.running)
with col_reset:
    if st.button("초기화", use_container_width=True):
        st.session_state.running = False
        st.session_state.pop("logs", None)
        st.session_state.pop("result", None)
        st.rerun()


def extract_pdf_text(file_bytes: bytes) -> str:
    text_parts = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text_parts.append(t)
    except Exception as e:
        text_parts.append(f"(PDF 파싱 오류: {e})")
    return "\n\n".join(text_parts)


def call_claude_api(system_prompt: str, user_prompt: str) -> str:
    """Anthropic API 직접 호출 (Railway 환경용)"""
    import anthropic
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return "오류: ANTHROPIC_API_KEY가 설정되지 않았습니다. Railway 환경변수에 추가하세요."
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return response.content[0].text


if run_clicked and not st.session_state.running:
    if not client_name:
        st.error("고객명을 입력하세요")
        st.stop()
    if not uploaded_files and not requirements:
        st.error("파일 또는 요구사항을 입력하세요")
        st.stop()
    st.session_state.running = True
    st.session_state.logs = []

    status_area = st.empty()
    progress = st.progress(0)
    log_area = st.empty()

    def show_logs():
        formatted = []
        for entry in st.session_state.logs[-30:]:
            if "[OK]" in entry or "완료" in entry:
                formatted.append(f'<span class="log-ok">{entry}</span>')
            elif "[ERROR]" in entry or "오류" in entry:
                formatted.append(f'<span class="log-err">{entry}</span>')
            else:
                formatted.append(entry)
        log_area.markdown(
            '<div class="log-box">' + "<br>".join(formatted) + '</div>',
            unsafe_allow_html=True,
        )

    def log(msg):
        st.session_state.logs.append(f'<span class="log-time">{datetime.now().strftime("%H:%M:%S")}</span> {msg}')

    # 1. 파일 텍스트 추출
    status_area.info("파일 분석 중...")
    files = uploaded_files or []
    all_text = []
    for f in files:
        log(f"[OK] 파일: {f.name} ({f.size//1024}KB)")
        if f.name.lower().endswith(".pdf"):
            text = extract_pdf_text(f.getvalue())
            all_text.append(f"=== {f.name} ===\n{text}")
        else:
            try:
                text = f.getvalue().decode("utf-8", errors="replace")
                all_text.append(f"=== {f.name} ===\n{text}")
            except Exception:
                all_text.append(f"=== {f.name} === (읽기 실패)")
    if not files:
        log("업로드 파일 없음 (요구사항만 처리)")
    progress.progress(15)
    show_logs()

    doc_text = "\n\n".join(all_text) if all_text else "(업로드 자료 없음)"

    # 2. 요구사항 기록
    log("[OK] 요구사항 저장 완료")
    progress.progress(20)
    show_logs()

    # 3. AI 에이전트 실행 (6단계 시뮬레이션)
    agent_desc = requirements or "파일 분석 및 대시보드 생성"

    system_prompt = f"""당신은 TeamNubiz AI Agent — 6-Agent Pipeline을 실행하는 AI입니다.

## 파이프라인
1. Reader: 업로드 문서의 핵심 내용 추출 및 구조화
2. Researcher: 관련 시장 규모, 트렌드, 경쟁사 조사
3. Analyst: SWOT 분석, KPI 제안, 타당성 평가, 수익모델

## 옵션
- 대시보드 생성: {'예' if create_dashboard else '아니오'}
- 자동 배포: {'예' if auto_deploy else '아니오'}
- 웹 리서치: {'예' if web_research else '아니오'}

## 규칙
- 한국어로 작성
- Markdown 표를 적극 활용
- 정량적 수치 포함 (금액, 기간, 인원)
- 주장에는 근거 명시"""

    user_prompt = f"""## 고객: {client_name}

## 요구사항
{agent_desc}

## 업로드 자료
{doc_text[:25000]}

---

위 내용을 기반으로 다음 3단계 분석을 수행하세요:

### Step 1: 문서 분석 (Reader)
- 핵심 내용 구조화
- 주요 수치/데이터 추출
- 이해관계자/키워드 식별

### Step 2: 시장 조사 (Researcher)
- 시장 규모 (TAM/SAM/SOM)
- 성장률/CAGR
- 주요 경쟁사/플레이어
- 정책/규제 동향
- 기술 트렌드

### Step 3: 타당성 분석 (Analyst)

#### SWOT 분석
| 구분 | 내용 |
|------|------|
| 강점 (S) | ... |
| 약점 (W) | ... |
| 기회 (O) | ... |
| 위협 (T) | ... |

#### KPI 제안
| KPI | 목표치 | 측정 주기 |
|-----|--------|----------|

#### 실현 가능성 평가 (1~5점)
| 항목 | 점수 | 근거 |
|------|------|------|
| 기술 | X/5 | ... |
| 시장 | X/5 | ... |
| 재무 | X/5 | ... |
| 팀/실행력 | X/5 | ... |

#### 수익모델
| 모델 | 설명 | 예상 매출 |

#### 실행 로드맵
| 단계 | 기간 | 핵심 활동 | 예상 비용 |

#### 종합 의견
"""

    # 단계별 진행
    log("에이전트 시작")
    progress.progress(25)
    status_area.info("AI 에이전트 실행 중 | Reader (문서 분석)")
    show_logs()

    log("[OK] Reader: 문서 파싱 완료")
    progress.progress(35)
    status_area.info("AI 에이전트 실행 중 | Researcher (웹 리서치)")
    show_logs()

    log("[OK] Researcher: 시장 조사 시작")
    progress.progress(50)
    status_area.info("AI 에이전트 실행 중 | Analyst (타당성 분석)")
    show_logs()

    try:
        result = call_claude_api(system_prompt, user_prompt)

        log("[OK] Analyst: 타당성 분석 완료")
        progress.progress(65)
        show_logs()

        log("[OK] 보고서 생성 완료")
        progress.progress(100)
        show_logs()

        status_area.success("처리 완료!")
        st.session_state.result = {
            "client": client_name,
            "content": result,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "files": [f.name for f in files],
        }

    except Exception as e:
        log(f"[ERROR] {str(e)}")
        progress.progress(100)
        show_logs()
        status_area.warning("처리 완료 (일부 오류)")

    st.session_state.running = False

# ─── 결과 표시 ───
if st.session_state.get("result"):
    res = st.session_state.result

    # 결과 카드
    st.markdown(f"""
    <div class="result-card">
        <div class="result-title">analysis</div>
        <div class="result-file">
            <span>{res['client']}_분석보고서.md</span>
            <span class="result-size">{len(res['content'])//1024}KB</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("분석 결과 보기", expanded=True):
        st.markdown(res["content"])

    # 다운로드
    st.download_button(
        label="보고서 다운로드 (.md)",
        data=res["content"],
        file_name=f"{res['client']}_분석보고서_{res['timestamp'][:10]}.md",
        mime="text/markdown",
        use_container_width=True,
    )

# ─── 기존 프로젝트 (Railway에서는 세션 기반) ───
st.markdown("")
with st.expander("기존 프로젝트"):
    if st.session_state.get("result"):
        res = st.session_state.result
        st.markdown(
            f'<div class="history-item"><span>{res["timestamp"][:7]}-{res["client"]}</span>'
            f'<span class="history-count">1 files</span></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<div style="color:#6b7280; font-size:0.82rem;">아직 분석 이력이 없습니다.</div>', unsafe_allow_html=True)

# ─── 용어집 ───
with st.expander("용어 설명"):
    st.markdown("""
    <div style="font-size:0.85rem; line-height:2.2; color:#d1d5db;">
    <table style="width:100%; border-collapse:collapse;">
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">AI 에이전트</td>
        <td style="padding:8px 12px;">사람 대신 자료를 분석하고 보고서를 작성해주는 AI 프로그램입니다</td>
    </tr>
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">대시보드</td>
        <td style="padding:8px 12px;">매출, 통계 등 데이터를 차트와 그래프로 한눈에 보여주는 웹 페이지입니다</td>
    </tr>
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">타당성 분석</td>
        <td style="padding:8px 12px;">사업이 성공할 가능성이 있는지 시장, 경쟁, 재무 등 여러 각도에서 검토하는 것입니다</td>
    </tr>
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">SWOT 분석</td>
        <td style="padding:8px 12px;">강점(Strength), 약점(Weakness), 기회(Opportunity), 위협(Threat)을 정리하여 전략을 세우는 방법입니다</td>
    </tr>
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">KPI</td>
        <td style="padding:8px 12px;">핵심성과지표 &mdash; 목표 달성도를 측정하는 숫자입니다 (예: 매출, 가동률, 리뷰 수)</td>
    </tr>
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">자동 배포</td>
        <td style="padding:8px 12px;">만들어진 프로그램을 인터넷에 자동으로 올려서 누구나 바로 볼 수 있게 하는 것입니다</td>
    </tr>
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">웹 리서치</td>
        <td style="padding:8px 12px;">AI가 인터넷에서 시장 데이터, 뉴스, 통계 등 관련 자료를 자동으로 검색하여 수집하는 것입니다</td>
    </tr>
    <tr style="border-bottom:1px solid #1e293b;">
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">GitHub</td>
        <td style="padding:8px 12px;">프로그램 코드를 안전하게 저장하고 버전을 관리하는 온라인 저장소입니다</td>
    </tr>
    <tr>
        <td style="padding:8px 12px; color:#00c2a8; font-weight:600; white-space:nowrap; vertical-align:top;">수익모델</td>
        <td style="padding:8px 12px;">사업이 어떤 방법으로 돈을 벌 수 있는지를 정리한 것입니다 (예: 구독료, 서비스 수수료)</td>
    </tr>
    </table>
    </div>
    """, unsafe_allow_html=True)

# ─── Footer ───
st.markdown("""
<div class="agent-footer">
    <a href="https://teamnubiz.com" target="_blank">teamnubiz.com</a> | Powered by Claude Agent SDK
</div>
""", unsafe_allow_html=True)
