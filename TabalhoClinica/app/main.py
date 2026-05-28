import streamlit as st
import os
import sys
import json
from datetime import datetime

sys.path.append(os.path.dirname(__file__))

from transcriber import transcrever_audio
from report_generator import gerar_prontuario
from pdf_generator import gerar_pdf

from audio_recorder_streamlit import audio_recorder
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Clínica Vida+", page_icon="🏥", layout="centered")
st.title("🏥 Clínica Vida+")
st.caption("Documentação médica automática via transcrição de áudio")
st.divider()

# ── ETAPA 1: ÁUDIO ──────────────────────────────────────────
st.subheader("1️⃣ Áudio da Consulta")

aba1, aba2 = st.tabs(["🎤 Gravar agora", "📁 Enviar arquivo"])

with aba1:
    st.info("Clique no microfone para iniciar e novamente para parar.")
    audio_bytes = audio_recorder(pause_threshold=3.0, sample_rate=16000)
    if audio_bytes:
        nome = f"consulta_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        caminho_audio = f"data/{nome}.wav"
        os.makedirs("data", exist_ok=True)
        with open(caminho_audio, "wb") as f:
            f.write(audio_bytes)
        st.session_state["audio_path"] = caminho_audio
        st.session_state["audio_nome"] = nome
        st.audio(audio_bytes, format="audio/wav")
        st.success("Áudio salvo!")

with aba2:
    arquivo = st.file_uploader("Envie o áudio", type=["wav", "mp3", "m4a", "ogg"])
    if arquivo:
        nome = f"consulta_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        ext = arquivo.name.split(".")[-1]
        caminho_audio = f"data/{nome}.{ext}"
        os.makedirs("data", exist_ok=True)
        with open(caminho_audio, "wb") as f:
            f.write(arquivo.read())
        st.session_state["audio_path"] = caminho_audio
        st.session_state["audio_nome"] = nome
        st.audio(caminho_audio)
        st.success("Arquivo carregado!")

st.divider()

# ── ETAPA 2: TRANSCRIÇÃO ─────────────────────────────────────
st.subheader("2️⃣ Transcrição")

if "audio_path" not in st.session_state:
    st.warning("Grave ou envie um áudio na etapa 1.")
else:
    if st.button("📝 Transcrever Áudio", type="primary"):
        with st.spinner("Transcrevendo com Whisper..."):
            texto = transcrever_audio(st.session_state["audio_path"])
            st.session_state["transcricao"] = texto

    if "transcricao" in st.session_state:
        st.session_state["transcricao"] = st.text_area(
            "Revise o texto se necessário:",
            value=st.session_state["transcricao"],
            height=200
        )

st.divider()

# ── ETAPA 3: PRONTUÁRIO ──────────────────────────────────────
st.subheader("3️⃣ Prontuário Médico")

if "transcricao" not in st.session_state:
    st.warning("Realize a transcrição na etapa 2.")
else:
    if st.button("🧠 Gerar Prontuário com IA", type="primary"):
        with st.spinner("Estruturando prontuário com LLaMA..."):
            prontuario = gerar_prontuario(st.session_state["transcricao"])
            st.session_state["prontuario"] = prontuario

if "prontuario" in st.session_state:
        p = st.session_state["prontuario"]
        pac = p.get("paciente", {})
        conduta = p.get("conduta", {})

        st.markdown("#### ✏️ Revise e edite os campos antes de exportar:")

        with st.expander("👤 Dados do Paciente", expanded=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                nome = st.text_input("Nome", value=pac.get("nome", ""))
            with col2:
                idade = st.text_input("Idade", value=pac.get("idade", ""))
            with col3:
                sexo = st.text_input("Sexo", value=pac.get("sexo", ""))

            col4, col5 = st.columns(2)
            with col4:
                data = st.text_input("Data da Consulta", value=p.get("data_consulta", ""))
            with col5:
                medico = st.text_input("Médico Responsável", value=p.get("medico_responsavel", ""))

        with st.expander("🔍 Clínica", expanded=True):
            queixa = st.text_area("Queixa Principal", value=p.get("queixa_principal", ""), height=80)
            historico = st.text_area("Histórico", value=p.get("historico", ""), height=100)
            hipotese = st.text_area("Hipótese Diagnóstica", value=p.get("hipotese_diagnostica", ""), height=80)

        with st.expander("💊 Conduta", expanded=True):
            meds_raw = ", ".join(conduta.get("medicamentos", []))
            meds_edit = st.text_input("Medicamentos (separados por vírgula)", value=meds_raw)

            exames_raw = ", ".join(conduta.get("exames_solicitados", []))
            exames_edit = st.text_input("Exames Solicitados (separados por vírgula)", value=exames_raw)

            orientacoes = st.text_area("Orientações", value=conduta.get("orientacoes", ""), height=80)

        with st.expander("📌 Outras Informações"):
            retorno = st.text_input("Retorno", value=p.get("retorno", ""))
            observacoes = st.text_area("Observações", value=p.get("observacoes", ""), height=80)

        # Monta o prontuário editado
        prontuario_editado = {
            "paciente": {"nome": nome, "idade": idade, "sexo": sexo},
            "data_consulta": data,
            "medico_responsavel": medico,
            "queixa_principal": queixa,
            "historico": historico,
            "hipotese_diagnostica": hipotese,
            "conduta": {
                "medicamentos": [m.strip() for m in meds_edit.split(",") if m.strip()],
                "exames_solicitados": [e.strip() for e in exames_edit.split(",") if e.strip()],
                "orientacoes": orientacoes
            },
            "retorno": retorno,
            "observacoes": observacoes
        }

        st.divider()

        # ── EXPORTAR ─────────────────────────────────────────
        st.subheader("4️⃣ Exportar")
        col3, col4 = st.columns(2)
        nome_arquivo = st.session_state.get("audio_nome", "prontuario")

        with col3:
            json_str = json.dumps(prontuario_editado, ensure_ascii=False, indent=2)
            st.download_button(
                "⬇️ Baixar JSON",
                data=json_str,
                file_name=f"{nome_arquivo}.json",
                mime="application/json"
            )

        with col4:
            caminho_pdf = f"data/{nome_arquivo}.pdf"
            gerar_pdf(prontuario_editado, caminho_pdf)
            with open(caminho_pdf, "rb") as f:
                st.download_button(
                    "⬇️ Baixar PDF",
                    data=f,
                    file_name=f"{nome_arquivo}.pdf",
                    mime="application/pdf"
                )

        with st.expander("🔍 Ver JSON completo"):
            st.json(prontuario_editado)