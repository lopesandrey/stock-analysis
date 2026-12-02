"""
System constants - Lists of stocks and sectors.
"""

from typing import Dict, List


# IBOV stock list for analysis
IBOV_STOCKS: List[str] = [
    "PETR4", "VALE3", "ITUB4", "BBDC4", "ABEV3", "B3SA3", "WEGE3",
    "RENT3", "PRIO3", "SUZB3", "GGBR4", "RADL3", "BBAS3",
    "RAIL3", "VIVT3", "EQTL3", "SBSP3", "CSAN3", "ENGI11",
    "HAPV3", "RDOR3", "MULT3", "FLRY3", "TOTS3", "MGLU3"
]


# Stock sectors for categorization
STOCK_SECTORS: Dict[str, str] = {
    "PETR4": "Energia",
    "VALE3": "Mineração",
    "ITUB4": "Bancos",
    "BBDC4": "Bancos",
    "ABEV3": "Bebidas",
    "B3SA3": "Financeiro",
    "WEGE3": "Indústria",
    "RENT3": "Locação",
    "PRIO3": "Energia",
    "SUZB3": "Papel e Celulose",
    "GGBR4": "Siderurgia",
    "RADL3": "Varejo Farmacêutico",
    "JBSS3": "Alimentos",
    "BBAS3": "Bancos",
    "RAIL3": "Logística",
    "VIVT3": "Telecomunicações",
    "EQTL3": "Energia Elétrica",
    "SBSP3": "Saneamento",
    "CSAN3": "Energia",
    "ENGI11": "Energia Elétrica",
    "HAPV3": "Saúde",
    "EMBR3": "Aviação",
    "RDOR3": "Saúde",
    "MULT3": "Shopping",
    "FLRY3": "Saúde",
    "TOTS3": "Tecnologia",
    "MGLU3": "Varejo"
}


# Mapping of sectors to macro categories
SECTOR_CATEGORIES: Dict[str, str] = {
    "Energia": "Commodities",
    "Mineração": "Commodities",
    "Papel e Celulose": "Commodities",
    "Siderurgia": "Commodities",
    "Bancos": "Financeiro",
    "Financeiro": "Financeiro",
    "Bebidas": "Consumo",
    "Alimentos": "Consumo",
    "Varejo": "Consumo",
    "Varejo Farmacêutico": "Consumo",
    "Indústria": "Indústria",
    "Locação": "Serviços",
    "Logística": "Serviços",
    "Telecomunicações": "Serviços",
    "Energia Elétrica": "Utilidades",
    "Saneamento": "Utilidades",
    "Saúde": "Saúde",
    "Shopping": "Imobiliário",
    "Tecnologia": "Tecnologia",
    "Aviação": "Transporte",
}
