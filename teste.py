import streamlit as st
import re

def extrair_dados_pauta_judicial(texto_pauta):
    # Captura o bloco entre o processo e a situação
    blocos = re.findall(r'Processo:\s+(\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4})(.*?)(?=Situação da audiência)', texto_pauta, re.DOTALL)
    
    resultados = []

    for num_processo, conteudo_bloco in blocos:
        # Busca Requerentes/Herdeiros
        termos_ativos = r'(?:Reqte|Herdeiro|Herdeira|Inventariante)\s+:\s+(.+)'
        lista_ativos = re.findall(termos_ativos, conteudo_bloco)

        # Busca Requeridos/Invtados
        termos_passivos = r'(?:Reqd[oa]|Invtado|Autor da Herança)\s+:\s+(.+)'
        lista_passivos = re.findall(termos_passivos, conteudo_bloco)

        # Lógica E OUTROS + CAIXA ALTA
        if lista_ativos:
            nome_ativo = lista_ativos[0].strip().upper()
            if len(lista_ativos) > 1:
                nome_ativo += " E OUTROS"
        else:
            nome_ativo = "NÃO IDENTIFICADO"

        if lista_passivos:
            nome_passivo = lista_passivos[0].strip().upper()
            if len(lista_passivos) > 1:
                nome_passivo += " E OUTROS"
        else:
            nome_passivo = "NÃO IDENTIFICADO"

        # Montagem do texto em CAIXA ALTA
        item = (
            f"PROCESSO: {num_processo.upper()}.\n"
            f"REQUERENTE: {nome_ativo}.\n"
            f"REQUERIDA: {nome_passivo}."
        )
        resultados.append(item)
    
    # Separar por 2 linhas em branco conforme solicitado
    return "\n\n\n".join(resultados)

def gerar_rtf(texto):
    # Cabeçalho RTF para espaçamento 1.0 e sem espaços extras entre parágrafos (\sa0)
    # Substitui quebras de linha por comandos RTF (\par)
    conteudo_rtf = texto.replace('\n', '\\par\n')
    rtf_final = r"{\rtf1\ansi\deff0 {\fonttbl {\f0 Arial;}} \f0\fs24 \sa0 \sl240 \slmult1 " + conteudo_rtf + "}"
    return rtf_final

# --- Interface Streamlit ---
st.set_page_config(page_title="Extrator RTF - CEJUSC", layout="wide")

st.title("⚖️ Extrator de Pauta (RTF + CAIXA ALTA)")

texto_entrada = st.text_area("COLE A PAUTA AQUI:", height=250)

if st.button("PROCESSAR PAUTA"):
    if texto_entrada.strip():
        resultado = extrair_dados_pauta_judicial(texto_entrada)
        
        if resultado:
            st.success("Processado com sucesso!")
            
            # Exibição na tela
            st.text_area("PRÉ-VISUALIZAÇÃO:", value=resultado, height=300)
            
            # Preparação do arquivo RTF
            dados_rtf = gerar_rtf(resultado)
            
            # Botão de Download
            st.download_button(
                label="📥 BAIXAR ARQUIVO .RTF",
                data=dados_rtf,
                file_name="pauta_formatada.rtf",
                mime="application/rtf"
            )
        else:
            st.error("Nenhum processo encontrado.")
    else:
        st.warning("Cole o texto antes de processar.")
