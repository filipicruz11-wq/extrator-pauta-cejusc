import streamlit as st
import re

def extrair_dados_pauta_judicial(texto_pauta):
    # Captura o bloco entre o processo e a situação
    blocos = re.findall(r'Processo:\s+(\d{7}-\d{2}\.\d{4}\.\d\.\d{2}\.\d{4})(.*?)(?=Situação da audiência)', texto_pauta, re.DOTALL)
    
    resultados = []

    for num_processo, conteudo_bloco in blocos:
        # Busca Requerentes/Herdeiros/Inventariantes
        termos_ativos = r'(?:Reqte|Herdeiro|Herdeira|Inventariante)\s+:\s+(.+)'
        lista_ativos = re.findall(termos_ativos, conteudo_bloco)

        # Busca Requeridos/Invtados/Autor da Herança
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

        # Montagem do texto conforme o NOVO PADRÃO solicitado
        item = (
            f"FEITO N.º - {num_processo}.\n"
            f"REQUERENTE/RECLAMANTE – {nome_ativo}.\n"
            f"REQUERIDO/RECLAMADO – {nome_passivo}."
        )
        resultados.append(item)
    
    return "\n\n\n".join(resultados)

def gerar_rtf(texto):
    # O segredo para os acentos no RTF é usar a codificação 'ansicpg1252' (Padrão Windows Brasil)
    # E formatar caracteres especiais para o padrão RTF
    conteudo_rtf = texto.replace('\n', '\\par\n')
    
    # Cabeçalho RTF robusto para aceitar acentuação e formatação de espaçamento
    cabecalho = r"{\rtf1\ansi\ansicpg1252\deff0{\fonttbl{\f0\fswiss\fcharset0 Arial;}}"
    configuracoes = r"\f0\fs24\sa0\sl240\slmult1 " # Fonte 12, Espaço 0 após, Espaçamento Simples
    
    rtf_final = cabecalho + configuracoes + conteudo_rtf + "}"
    
    # Transformamos para bytes usando latin-1 para garantir que o Word leia os acentos corretamente
    return rtf_final.encode('latin-1', errors='ignore')

# --- Interface Streamlit ---
st.set_page_config(page_title="Extrator Judiciário", layout="wide")

st.title("⚖️ Extrator de Pauta Araçatuba")

texto_entrada = st.text_area("COLE A PAUTA BRUTA ABAIXO:", height=250)

if st.button("GERAR TEXTO FORMATADO"):
    if texto_entrada.strip():
        resultado = extrair_dados_pauta_judicial(texto_entrada)
        
        if resultado:
            st.success("Dados processados com sucesso!")
            
            # Exibição na tela
            st.text_area("PRÉ-VISUALIZAÇÃO:", value=resultado, height=300)
            
            # Gerar arquivo para download
            dados_rtf = gerar_rtf(resultado)
            
            st.download_button(
                label="📥 BAIXAR ARQUIVO .RTF",
                data=dados_rtf,
                file_name="pauta_formatada.rtf",
                mime="application/rtf"
            )
        else:
            st.error("Nenhum processo encontrado no texto.")
    else:
        st.warning("O campo está vazio.")
