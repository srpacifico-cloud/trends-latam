import streamlit as st
import concurrent.futures
from dotenv import load_dotenv

load_dotenv()
from src.collector import fetch_trending_searches
from src.ai_analyzer import analyze_term
from src.constants import COUNTRIES
from src.auth import (
    init_admin,
    authenticate,
    register_user,
    get_pending_users,
    approve_user,
    reject_user,
    is_admin,
    is_approved,
    set_user_api_config,
    get_user_api_config,
)
from src.mailer import send_registration_notification

st.set_page_config(
    page_title="Trends LATAM — Monitor de Tendências",
    page_icon="🌎",
    layout="wide",
)

init_admin()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "trends_df" not in st.session_state:
    st.session_state.trends_df = None
if "analyses" not in st.session_state:
    st.session_state.analyses = {}
if "last_country" not in st.session_state:
    st.session_state.last_country = None
if "auto_expand" not in st.session_state:
    st.session_state.auto_expand = False
if "api_configured" not in st.session_state:
    st.session_state.api_configured = False
if "api_key" not in st.session_state:
    st.session_state.api_key = ""
if "llm_provider" not in st.session_state:
    st.session_state.llm_provider = "google"


def _logout():
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.trends_df = None
    st.session_state.analyses = {}
    st.rerun()


def _login_form():
    st.title("🌎 Trends LATAM")
    st.markdown("Faça login para acessar o monitor de tendências.")

    tab1, tab2 = st.tabs(["Entrar", "Cadastrar"])

    with tab1:
        with st.form("login"):
            u = st.text_input("Usuário")
            p = st.text_input("Senha", type="password")
            if st.form_submit_button("Entrar", type="primary"):
                if authenticate(u, p):
                    cfg = get_user_api_config(u)
                    st.session_state.logged_in = True
                    st.session_state.username = u
                    st.session_state.api_key = cfg["api_key"]
                    st.session_state.llm_provider = cfg["provider"]
                    st.session_state.api_configured = bool(cfg["api_key"] or cfg["provider"] == "ollama")
                    st.rerun()
                else:
                    st.error("Usuário ou senha inválidos.")

    with tab2:
        with st.form("register"):
            new_u = st.text_input("Criar usuário")
            new_p = st.text_input("Criar senha", type="password")
            new_email = st.text_input("Email")
            if st.form_submit_button("Solicitar cadastro", type="secondary"):
                result = register_user(new_u, new_p, new_email)
                if result == "ok":
                    send_registration_notification(new_u, new_email)
                    st.success(
                        "Cadastro solicitado! Aguarde a aprovação do administrador."
                    )
                else:
                    st.error(result)


def _pending_page():
    st.title("🌎 Trends LATAM")
    st.info("Seu cadastro está pendente de aprovação pelo administrador.")
    if st.button("Sair"):
        _logout()


def _admin_section():
    pending = get_pending_users()
    if not pending:
        return

    st.divider()
    st.subheader(f"👥 Cadastros pendentes ({len(pending)})")

    for u in pending:
        col1, col2, col3 = st.columns([3, 2, 1])
        col1.write(f"**{u['username']}**")
        col2.write(u["email"])
        with col3:
            if st.button("✅ Aprovar", key=f"app_{u['username']}"):
                approve_user(u["username"])
                st.rerun()
            if st.button("❌ Rejeitar", key=f"rej_{u['username']}"):
                reject_user(u["username"])
                st.rerun()


def _main_app():
    with st.sidebar:
        st.markdown(f"**👤 {st.session_state.username}**")
        if st.button("Sair", type="secondary"):
            _logout()

        st.divider()
        st.header("Configurações")

        selected_country = st.selectbox(
            "Selecione o país",
            list(COUNTRIES.keys()),
            key="country_selector",
        )
        country_info = COUNTRIES[selected_country]
        st.caption("Fonte: Google News RSS")

        st.divider()

        with st.popover("🔑 Configurar API", use_container_width=True):
            provider = st.selectbox(
                "Provedor",
                ["google", "deepseek", "openai", "ollama"],
                index=0,
                label_visibility="collapsed",
            )
            key_value = st.text_input(
                "Chave da API",
                type="password",
                placeholder="Cole sua chave aqui",
                value=st.session_state.api_key if st.session_state.api_key else "",
            )

            if st.button("Salvar configuração", type="primary"):
                st.session_state.api_key = key_value
                st.session_state.llm_provider = provider
                st.session_state.api_configured = bool(key_value or provider == "ollama")
                set_user_api_config(
                    st.session_state.username,
                    provider,
                    key_value,
                )
                st.success("Configuração salva para seu usuário!")

        if st.session_state.api_configured:
            st.caption(f"✅ API configurada: {st.session_state.llm_provider}")
        else:
            st.caption("⚠️ Configure a API para usar IA")

        st.divider()

        buscar = st.button(
            "🔍 Buscar Tendências",
            type="primary",
            width="stretch",
        )

    if is_admin(st.session_state.username):
        _admin_section()

    if buscar:
        with st.spinner("Buscando tendências..."):
            try:
                df = fetch_trending_searches(country_info["code"], country_info)
                st.session_state.trends_df = df
                st.session_state.last_country = selected_country
                st.session_state.analyses = {}
            except ValueError as e:
                st.error(str(e))
            except Exception as e:
                st.error(f"Erro inesperado ao buscar tendências: {e}")

    current_df = st.session_state.trends_df
    active_country = st.session_state.last_country

    if current_df is not None and active_country is not None:
        st.subheader(f"📊 Termos em Alta — {active_country}")
        st.dataframe(
            current_df[["#", "Termo"]],
            use_container_width=True,
            hide_index=True,
        )

        terms = current_df["Termo"].tolist()
        st.divider()

        api_key = st.session_state.api_key
        llm_provider = st.session_state.llm_provider

        if not st.session_state.api_configured:
            st.warning("Configure a chave da API no botão 🔑 da sidebar antes de analisar.")
        else:
            col_left, _ = st.columns([1, 3])
            with col_left:
                analisar_todos = st.button(
                    "🤖 Analisar Todos com IA",
                    type="secondary",
                    width="stretch",
                )

            if analisar_todos:
                terms_to_analyze = [
                    t for t in terms
                    if t not in st.session_state.analyses
                    or st.session_state.analyses[t].get("status") == "error"
                ]

                if not terms_to_analyze:
                    st.info("Todos os termos já foram analisados.")
                else:
                    bar = st.progress(0.0, text="Iniciando análises paralelas...")
                    status = st.empty()

                    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                        futures = {
                            pool.submit(analyze_term, term, active_country, api_key, llm_provider): term
                            for term in terms_to_analyze
                        }

                        for i, future in enumerate(
                            concurrent.futures.as_completed(futures), 1
                        ):
                            term = futures[future]
                            try:
                                st.session_state.analyses[term] = future.result()
                            except Exception as e:
                                st.session_state.analyses[term] = {
                                    "status": "error",
                                    "content": f"Erro inesperado na análise: {e}",
                                }
                            bar.progress(
                                i / len(terms_to_analyze),
                                text=f"Concluídos: {i}/{len(terms_to_analyze)}",
                            )
                            status.text(f"Último: {term[:50]}")

                    status.text("✅ Todas as análises concluídas!")
                    st.session_state.auto_expand = True
                    st.rerun()

        def _is_relevant(entry):
            return (
                entry is not None
                and entry.get("status") == "ok"
                and entry.get("content", "").strip() != "IGNORAR"
            )

        ok_count = sum(
            1 for t in terms
            if _is_relevant(st.session_state.analyses.get(t))
        )

        if ok_count > 0:
            st.subheader(f"🔎 Análises ({ok_count} relevantes de {len(terms)} termos)")
        else:
            st.subheader("🔎 Análises Individuais")

        for _, row in current_df.iterrows():
            term = row["Termo"]
            result = st.session_state.analyses.get(term)

            if result is not None and result.get("content", "").strip() == "IGNORAR":
                continue

            with st.expander(
                f"📌 {term}",
                expanded=(
                    result is not None
                    and result.get("status") == "ok"
                    and st.session_state.auto_expand
                ),
            ):
                if result is None:
                    if st.button(
                        "Analisar este termo",
                        key=f"analyze_{term}",
                        width="stretch",
                    ):
                        with st.spinner(f"Analisando '{term}'..."):
                            st.session_state.analyses[term] = analyze_term(
                                term, active_country, api_key, llm_provider
                            )
                        st.rerun()
                elif result.get("status") == "ok":
                    st.markdown(result["content"])
                else:
                    st.warning(result["content"])
                    if st.button(
                        "🔄 Tentar novamente",
                        key=f"retry_{term}",
                        width="stretch",
                    ):
                        with st.spinner(f"Reanalisando '{term}'..."):
                            st.session_state.analyses[term] = analyze_term(
                                term, active_country, api_key, llm_provider
                            )
                        st.rerun()

        if st.session_state.auto_expand:
            st.session_state.auto_expand = False

    else:
        st.info(
            "👈 Selecione um país e clique em **\"Buscar Tendências\"** para começar."
        )


# Route: login → pending → main
if not st.session_state.logged_in:
    _login_form()
elif not is_approved(st.session_state.username):
    _pending_page()
else:
    _main_app()
