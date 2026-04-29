import streamlit as st
from bs4 import BeautifulSoup
from Scaper import fetch_page, extract_data, follow_internal_links
from expoter import to_csv_bytes, to_json_bytes
from Utils import validate_and_normalize_url

st.set_page_config(page_title="Collecteur de données web", page_icon="", layout="wide")

st.title(" Application de collecte de données en ligne MYA")
st.markdown("Collectez automatiquement des informations depuis n'importe quelle page web.")

with st.sidebar:
    st.header(" Paramètres")
    data_type = st.multiselect(
        "Éléments à extraire :",
        options=["titres (h1-h3)", "paragraphes", "liens", "images", "tous les textes"],
        default=["titres (h1-h3)", "paragraphes"]
    )
    timeout = st.slider("Délai d'attente (secondes)", 5, 30, 10)
    user_agent = st.text_input(
        "User-Agent personnalisé",
        value="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    follow_links = st.checkbox("Suivre les liens internes (premier niveau)", value=False)


url_input = st.text_input("Entrez l'URL complète de la page à analyser :", placeholder="https://example.com")

if st.button("Lancer la collecte", type="primary"):
    if not url_input:
        st.error("Veuillez entrer une URL.")
    else:
        valid, url_or_error = validate_and_normalize_url(url_input)
        if not valid:
            st.error(url_or_error)
            st.stop()

        with st.spinner("Collecte en cours... Veuillez patienter."):
            if follow_links:
                st.info("Suivi des liens internes activé (jusqu'à 3 pages).")
                results = follow_internal_links(
                    start_url=url_or_error,
                    data_types=data_type,
                    timeout=timeout,
                    user_agent=user_agent,
                    max_pages=3
                )
            else:
                response = fetch_page(url_or_error, timeout, user_agent)
                if response is None:
                    st.error("Impossible de récupérer la page.")
                    st.stop()
                soup = BeautifulSoup(response.content, 'html.parser')
                data = extract_data(soup, url_or_error, data_type)
                results = [{"url": url_or_error, "data": data}]

            st.success(f"Collecte terminée ! {len(results)} page(s) analysée(s).")

            tab1, tab2, tab3 = st.tabs(["Aperçu", "Téléchargement", "Code HTML source"])

            with tab1:
                for page in results:
                    st.subheader(f"Page : {page['url']}")
                    data = page['data']
                    if "titres" in data and data["titres"]:
                        st.write("**Titres trouvés :**")
                        for t in data["titres"]:
                            st.write(f"- {t['type'].upper()} : {t['texte']}")
                    if "paragraphes" in data and data["paragraphes"]:
                        with st.expander("Voir les paragraphes"):
                            for i, p in enumerate(data["paragraphes"][:10]):
                                st.write(f"{i+1}. {p[:200]}..." if len(p) > 200 else f"{i+1}. {p}")
                            if len(data["paragraphes"]) > 10:
                                st.info(f"... et {len(data['paragraphes'])-10} autres.")
                    if "liens" in data and data["liens"]:
                        with st.expander(f"Liens ({len(data['liens'])})"):
                            import pandas as pd
                            st.dataframe(pd.DataFrame(data["liens"]))
                    if "images" in data and data["images"]:
                        with st.expander(f"Images ({len(data['images'])})"):
                            import pandas as pd
                            st.dataframe(pd.DataFrame(data["images"]))
                    if "texte_complet" in data:
                        with st.expander("Texte complet"):
                            st.text(data["texte_complet"][:1000] + ("..." if len(data["texte_complet"]) > 1000 else ""))
                    st.markdown("---")

            with tab2:
                st.subheader("Exporter les données collectées")
                csv_bytes = to_csv_bytes(results)
                json_bytes = to_json_bytes(results)
                st.download_button(" Télécharger en CSV", data=csv_bytes, file_name="collecte.csv", mime="text/csv")
                st.download_button(" Télécharger en JSON", data=json_bytes, file_name="collecte.json", mime="application/json")

            with tab3:
                st.subheader("Code HTML de la page principale")
                if not follow_links and response:
                    st.code(response.text[:5000], language="html")
                    if len(response.text) > 5000:
                        st.warning("Affichage tronqué à 5000 caractères.")
                    else:
                        st.info("Affichage du HTML desactive en mode suivi de liens.")

st.markdown("---")
st.caption("Application modulaire de collecte de donnees | Respectez les conditions d'utilisation des sites")