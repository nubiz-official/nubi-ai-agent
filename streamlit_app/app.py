"""
TeamNubiz AI Agent — 고객 의뢰 접수 및 AI 분석 플랫폼 (Railway 배포용)
Anthropic API 직접 사용 (Claude CLI 불필요)

6-Agent Pipeline:
  1. Reader    → 문서 파싱/요약
  2. Researcher → 시장/경쟁 조사
  3. Analyst    → SWOT/KPI/타당성 분석
"""
import streamlit as st
import os
import io
import pdfplumber
from datetime import datetime

st.set_page_config(
    page_title="TeamNubiz AI Agent",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─── CSS ───
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;800;900&display=swap');
html, body, [class*="st-"], h1, h2, h3, h4, h5, h6, p, span, div, li, a, button, label {
    font-family: 'Noto Sans KR', sans-serif !important;
}
h1, h2, h3 { font-weight: 700 !important; color: #e8eaf2 !important; }
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] { background: transparent !important; }
.stDeployButton {display: none;}
label, .stTextInput label, .stTextArea label { color: #e8eaf2 !important; }
p, span, div { color: #c9cdd5; }
[data-testid="stExpander"] summary span { color: #e8eaf2 !important; font-weight: 600 !important; }
[data-testid="stExpander"] [data-testid="stIconMaterial"],
[data-testid="stExpander"] [data-testid="stIconMaterial"] * {
    font-family: 'Material Symbols Rounded' !important;
    font-size: 0 !important;
}
[data-testid="stExpander"] [data-testid="stIconMaterial"]::before {
    content: "\\25B6"; font-family: 'Noto Sans KR', sans-serif !important; font-size: 12px !important;
}
[data-testid="stExpander"][open] [data-testid="stIconMaterial"]::before {
    content: "\\25BC";
}
.block-container { max-width: 720px !important; padding-top: 2rem !important; }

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
.agent-desc { color: #9ca3af; font-size: 0.88rem; margin-top: 16px; line-height: 1.7; }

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

.file-chip {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(0,194,168,0.08); border: 1px solid rgba(0,194,168,0.2);
    border-radius: 8px; padding: 5px 14px; margin: 3px 4px;
    font-size: 0.78rem; color: #00c2a8; font-weight: 500;
}

.agent-footer {
    text-align: center; padding: 24px 0 8px;
    font-size: 0.72rem; color: #374151;
}
</style>
""", unsafe_allow_html=True)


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


def call_claude(system_prompt: str, user_prompt: str) -> str:
    import anthropic
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return "오류: ANTHROPIC_API_KEY가 설정되지 않았습니다."
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=8000,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return response.content[0].text


# ─── Hero ───
st.markdown("""
<div class="agent-hero">
    <div class="agent-logo">NUBIZ</div>
    <div class="agent-badge">AI AGENT</div>
    <div class="agent-desc">
        파일을 업로드하고 요구사항을 입력하면<br>
        AI가 분석 → 보고서를 자동으로 생성합니다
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
    type=["pdf", "txt", "docx", "xlsx", "csv", "png", "jpg"],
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
    placeholder="예:\n- 타당성 분석 보고서 작성\n- SWOT 분석, KPI, 수익모델 포함\n- 시장 규모 및 경쟁사 조사",
    height=120,
    label_visibility="collapsed",
)

# ─── Step 4 ───
st.markdown('<div class="step-label"><div class="step-dot">4</div><div class="step-text">옵션</div></div>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    web_research = st.checkbox("웹 리서치 포함", value=True)
with col2:
    include_swot = st.checkbox("SWOT/KPI 분석", value=True)

st.markdown("")

# ─── State ───
if "agent_result" not in st.session_state:
    st.session_state.agent_result = None

run_clicked = st.button("실행", type="primary", use_container_width=True)

if run_clicked:
    if not client_name:
        st.error("고객명을 입력하세요")
        st.stop()
    if not uploaded_files and not requirements:
        st.error("파일 또는 요구사항을 입력하세요")
        st.stop()

    # 파일 텍스트 추출
    with st.spinner("자료 분석 중..."):
        all_text = []
        for uf in uploaded_files or []:
            if uf.name.lower().endswith(".pdf"):
                text = extract_pdf_text(uf.getvalue())
                all_text.append(f"=== {uf.name} ===\n{text}")
            else:
                try:
                    text = uf.getvalue().decode("utf-8", errors="replace")
                    all_text.append(f"=== {uf.name} ===\n{text}")
                except Exception:
                    all_text.append(f"=== {uf.name} === (읽기 실패)")

        doc_text = "\n\n".join(all_text) if all_text else "(업로드 자료 없음)"

    # 프롬프트 구성
    system_prompt = f"""당신은 TeamNubiz AI Agent입니다.
고객의 요구사항과 업로드된 자료를 분석하여 종합 보고서를 작성합니다.

## 분석 파이프라인
1. **문서 요약**: 업로드된 자료의 핵심 내용 추출
2. **시장 조사**: 관련 시장 규모, 트렌드, 경쟁사 분석{'  (활성화됨)' if web_research else ' (비활성)'}
3. **타당성 분석**: {'SWOT, KPI, 수익모델 포함' if include_swot else '기본 분석'}

## 규칙
- 한국어로 작성
- Markdown 표를 적극 활용
- 주장에는 근거 명시
- 정량적 수치 포함 (금액, 기간, 인원)"""

    user_prompt = f"""## 고객: {client_name}

## 요구사항
{requirements or '업로드 자료를 분석하여 종합 보고서를 작성해주세요.'}

## 업로드 자료
{doc_text[:25000]}

---

위 내용을 기반으로 다음 구조의 보고서를 작성해주세요:

### 1. 핵심 요약 (Executive Summary)
- 3~5줄 핵심 요약

### 2. 문서 분석
- 핵심 내용 구조화
- 주요 수치/데이터 추출

### 3. 시장 분석
- 시장 규모 (TAM/SAM/SOM)
- 성장률/트렌드
- 주요 경쟁사/플레이어
- 규제 환경

### 4. {'SWOT 분석' if include_swot else '핵심 이슈'}
{'- 강점 (Strengths)' if include_swot else ''}
{'- 약점 (Weaknesses)' if include_swot else ''}
{'- 기회 (Opportunities)' if include_swot else ''}
{'- 위협 (Threats)' if include_swot else ''}

### 5. {'KPI 제안' if include_swot else '핵심 지표'}
| KPI | 목표치 | 측정 주기 |

### 6. 실행 로드맵
| 단계 | 기간 | 핵심 활동 | 예상 비용 |

### 7. 결론 및 권고
"""

    # Claude API 호출
    with st.spinner("AI 분석 진행 중... (1~3분 소요)"):
        try:
            result = call_claude(system_prompt, user_prompt)
            st.session_state.agent_result = {
                "client": client_name,
                "content": result,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "files": [f.name for f in (uploaded_files or [])],
            }
        except Exception as e:
            st.error(f"API 오류: {str(e)}")

# ─── 결과 ───
if st.session_state.agent_result:
    res = st.session_state.agent_result
    st.markdown("---")
    st.markdown(f"### 분석 결과 — {res['client']}")
    st.caption(f"분석일: {res['timestamp']} | 자료: {', '.join(res['files']) or '없음'}")

    st.markdown(res["content"])

    # 다운로드
    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            label="Markdown 다운로드",
            data=res["content"],
            file_name=f"{res['client']}_분석보고서_{res['timestamp'][:10]}.md",
            mime="text/markdown",
            use_container_width=True,
        )

# ─── 용어 설명 ───
with st.expander("용어 설명"):
    st.markdown("""
| 용어 | 설명 |
|------|------|
| **AI 에이전트** | 사람 대신 자료를 분석하고 보고서를 작성해주는 AI 프로그램 |
| **타당성 분석** | 사업 성공 가능성을 시장, 경쟁, 재무 등 여러 각도에서 검토 |
| **SWOT 분석** | 강점/약점/기회/위협을 정리하여 전략을 세우는 방법 |
| **KPI** | 핵심성과지표 — 목표 달성도를 측정하는 숫자 (예: 매출, 가동률) |
| **TAM/SAM/SOM** | 전체 시장 / 접근 가능 시장 / 실제 획득 가능 시장 규모 |
| **웹 리서치** | AI가 인터넷에서 시장 데이터, 뉴스 등을 자동 검색하는 것 |
    """)

# ─── Footer ───
st.markdown("""
<div class="agent-footer">
    TeamNubiz AI Agent &mdash; Powered by NUBiPLOT + Claude API<br>
    &copy; 2026 TeamNubiz
</div>
""", unsafe_allow_html=True)
