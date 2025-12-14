import streamlit as st
import pandas as pd
from mistralai import Mistral
from pypdf import PdfReader
st.set_page_config(page_title="PC STORAGE", layout="wide")
API_KEY = st.secrets["MISTRAL_API_KEY"]
NOM_BDD = "RESULTAT_FINAL_PROPRE.xlsx"
def system_style():
    st.markdown("""
    <style>
    
    @import url('https://fonts.googleapis.com/css2?family=Pixelify+Sans&display=swap');
    
    
    .stApp {
        background-color: #ffffff;
        font-family: 'Pixelify Sans', sans-serif;
        color: #404040;
    }

    
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}

    
    h1 {
       
        background-color: #f7ecdf; 
        color: #ffffff;
        
        font-family: 'Pixelify Sans';
        font-size: 30px;
        font-weight: 400; 
        
        padding: 15px;
        text-align: center;
        text-transform: lowercase; 
        margin-bottom: 20px;
        
       
        border: none;
        box-shadow: none;
   
    }

   
    .stFileUploader {
        border: 2px dashed #f7ecdf;
        background-color: #fafafa;
        padding: 15px;
        border-radius: 8px;
    }
    
    .stButton>button {
        background-color: #c7b299 !important;
        color: white !important;
        border: none !important;
        font-family: 'Pixelify Sans',!important;
        font-size: 18px !important;
        border-radius: 8px !important;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #eee;
    }
    </style>
    """, unsafe_allow_html=True)
system_style()


def extraire_texte_pdf(file):
    try:
        reader = PdfReader(file)
        return "".join([p.extract_text() for p in reader.pages])
    except: return ""

def analyser_cv_avec_ia(texte):
    client = Mistral(api_key=API_KEY)
    try:
        resp = client.chat.complete(model="mistral-tiny", messages=[{"role":"user", "content":f"Analyse ce CV: {texte[:2000]}. Extrais 8 compétences techniques (mots clés). Réponds juste par les mots séparés par virgules."}])
        return [x.strip().lower() for x in resp.choices[0].message.content.split(',')]
    except: return []




st.markdown('<div style="text-align:center;"><img src="https://img.pokemondb.net/sprites/black-white/anim/normal/porygon.gif"></div>', unsafe_allow_html=True)

st.title("Internship Finder")

st.write("INSERT DATA (PDF) BELOW:")

uploaded_file = st.file_uploader(" ", type="pdf") 

if uploaded_file:
    with st.spinner("PROCESSING..."):
        texte = extraire_texte_pdf(uploaded_file)
        
        if len(texte) > 50:
            mots_cles = analyser_cv_avec_ia(texte)
            
            st.success("SCAN COMPLETE!")
            st.write(f"**DETECTED:** `{', '.join(mots_cles)}`")
            
            try:
                df = pd.read_excel(NOM_BDD)
                # Filtre exact de ton code de base
                res = df[df.apply(lambda r: any(m in str(r['titre']).lower() or m in str(r['domaine_propre']).lower() for m in mots_cles), axis=1)]
                
                if len(res) > 0:
                    st.balloons()
                    st.markdown(f"### FOUND {len(res)} ITEMS!")
                    st.dataframe(res[['titre', 'nomEmployeur', 'ville_propre']], use_container_width=True)
                else:
                    st.warning("NO DATA FOUND IN BOX.")
            except:
                st.error("ERROR: DATABASE DISCONNECTED.")