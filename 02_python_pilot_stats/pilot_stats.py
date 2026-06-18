import pandas as pd
from scipy import stats

def evaluate_pilot_performance(test_group, control_group):
    """
    Realiza Teste T de Student para amostras independentes.
    Compara o faturamento médio incremental entre grupo Piloto e Controle.
    """
    # 1. Estatística Descritiva
    mean_test = test_group.mean()
    mean_control = control_group.mean()
    uplift = (mean_test - mean_control) / mean_control
    
    # 2. Teste de Hipótese (Significância Estatística)
    t_stat, p_value = stats.ttest_ind(test_group, control_group)
    
    # 3. Resultado Assertivo para Executivos
    is_significant = p_value < 0.05
    
    return {
        "Uplift": f"{uplift:.2%}",
        "P-Value": round(p_value, 4),
        "Significant": is_significant,
        "Recommendation": "Escalar Piloto" if is_significant else "Revisar Premissas"
    }
