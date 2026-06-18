import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.seasonal import seasonal_decompose


class CommercialForecastingSystem:
    """Sistema modular para análise de tendências, decomposição de séries temporais

    e previsão de demanda orientada a planos de ação comerciais.
    """

    def __init__(self, data_path: str = None):
        self.data_path = data_path
        self.df_raw = None
        self.df_weekly = None
        self.model_fitted = None

    def load_and_preprocess(self) -> pd.DataFrame:
        """Carrega os dados históricos de vendas e consolida a série temporal em

        visões semanais para reduzir o ruído causado por dias úteis e feriados.
        """
        # Criação de dados sintéticos estruturados para simular o ambiente de produção do GCP
        date_range = pd.date_range(
            start="2024-01-01", end="2026-06-01", freq="D"
        )
        np.random.seed(42)

        # Simulação de comportamento real: tendência linear de alta + sazonalidade anual forte + ruído estatístico
        base_sales = np.linspace(1500, 3200, len(date_range))
        seasonality = 400 * np.sin(2 * np.pi * date_range.dayofyear / 365.25)
        noise = np.random.normal(0, 120, len(date_range))

        self.df_raw = pd.DataFrame(
            {"data": date_range, "sell_out_valor": base_sales + seasonality + noise}
        )

        # Conversão e definição de índice temporal para manipulação estatística
        self.df_raw["data"] = pd.to_datetime(self.df_raw["data"])
        self.df_raw.set_index("data", inplace=True)

        # Agrupamento por frequência semanal ('W'), aplicando soma no faturamento líquido de sell-out
        self.df_weekly = (
            self.df_raw["sell_out_valor"].resample("W").sum().to_frame()
        )
        return self.df_weekly

    def decompose_trends(self, period: int = 52) -> dict:
        """Isola a tendência estrutural de longo prazo removendo as oscilações

        sazonais cíclicas através da decomposição clássica aditiva.
        """
        if self.df_weekly is None:
            self.load_and_preprocess()

        # Decomposição matemática: Série = Tendência + Sazonalidade + Resíduo
        decomposition = seasonal_decompose(
            self.df_weekly["sell_out_valor"], model="additive", period=period
        )

        trend = decomposition.trend
        recent_trend = trend.dropna().tail(8)

        # Cálculo da taxa de variação percentual da tendência no último bimestre analisado
        growth_rate = (recent_trend.iloc[-1] - recent_trend.iloc[0]) / recent_trend.iloc[0]

        return {
            "decomposition_object": decomposition,
            "recent_trend_growth": growth_rate,
        }

    def train_forecast_model(self, steps_ahead: int = 12) -> pd.DataFrame:
        """Aplica o algoritmo de Tripla Suavização Exponencial (Holt-Winters)

        com componentes aditivos de tendência e sazonalidade para projetar cenários futuros.
        """
        if self.df_weekly is None:
            self.load_and_preprocess()

        # O modelo Holt-Winters captura simultaneamente o crescimento linear e os picos sazonais recorrentes
        self.model_fitted = ExponentialSmoothing(
            self.df_weekly["sell_out_valor"],
            trend="add",
            seasonal="add",
            seasonal_periods=52,  # Janela de sazonalidade baseada em semanas do ano
        ).fit()

        # Geração das previsões pontuais para o horizonte definido (ex: próximas 12 semanas)
        forecast_array = self.model_fitted.forecast(steps_ahead)

        forecast_df = pd.DataFrame(
            {"demanda_projetada": forecast_array},
            index=pd.date_range(
                start=self.df_weekly.index[-1] + pd.Timedelta(weeks=1),
                periods=steps_ahead,
                freq="W",
            ),
        )
        return forecast_df

    def generate_commercial_action_plans(
        self, forecast_df: pd.DataFrame, trend_growth: float
    ) -> dict:
        """Traduz as métricas do modelo em tomadas de decisão estratégicas de

        curto e médio prazo para mitigar riscos de ruptura ou superaquecimento de estoque.
        """
        current_volume = self.df_weekly["sell_out_valor"].iloc[-1]
        projected_peak = forecast_df["demanda_projetada"].max()

        plans = {"curto_prazo": [], "medio_prazo": []}

        # Lógica de negócio 1: Ações de Curto Prazo baseadas em picos de demanda iminentes
        if projected_peak > current_volume * 1.12:
            plans["curto_prazo"].append(
                f"ALERTA DE RUPTURA: Projeção detectou pico sazonal com aumento de {((projected_peak/current_volume)-1):.1%} na demanda. "
                "Ação recomendada: Elevar os níveis de estoque de segurança e antecipar ordens de compra junto aos fornecedores imediatamente."
            )
        else:
            plans["curto_prazo"].append(
                "ESTABILIDADE DE GIRO: Demanda projetada mantem-se linear em relação ao histórico recente. "
                "Ação recomendada: Manter o fluxo regular de abastecimento sem necessidade de alocação de capital extra em inventário."
            )

        # Lógica de negócio 2: Ações de Médio Prazo baseadas na aceleração ou desaceleração da tendência estrutural
        if trend_growth > 0.02:
            plans["medio_prazo"].append(
                f"EXPANSÃO ESTRUTURAL: Tendência subjacente em aceleração real de {trend_growth:.2%}. "
                "Ação recomendada: Expandir limites de crédito para parceiros comerciais de alta performance e revisar metas trimestrais para cima."
            )
        elif trend_growth < -0.01:
            plans["medio_prazo"].append(
                f"DESACELERAÇÃO DETECTADA: Tendência apresenta perda de tração de {trend_growth:.2%}. "
                "Ação recomendada: Desenvolver campanhas agressivas de sell-out, revisar elasticidade de preço e renegociar contratos para evitar obsolescência de produtos."
            )
        else:
            plans["medio_prazo"].append(
                "CONSOLIDAÇÃO DE MERCADO: Tendência de crescimento estável dentro das margens previstas. "
                "Ação recomendada: Otimizar o mix de produtos de maior margem e focar em eficiência de distribuição logística."
            )

        return plans


# Execução e teste estruturado do pipeline preditivo
if __name__ == "__main__":
    # Inicialização do pipeline
    forecaster = CommercialForecastingSystem()
    weekly_sales = forecaster.load_and_preprocess()

    # Execução das análises de tendência e modelagem preditiva
    metrics = forecaster.decompose_trends()
    predictions = forecaster.train_forecast_model(steps_ahead=12)

    # Geração dos planos automáticos direcionados à operação comercial
    strategic_plans = forecaster.generate_commercial_action_plans(
        predictions, metrics["recent_trend_growth"]
    )

    # Saída formatada para validação de resultados
    print("==================================================")
    print("   DIAGNÓSTICO PREDITIVO E TENDÊNCIAS COMERCIAIS   ")
    print("==================================================")
    print(
        f"Crescimento Médio da Tendência (Últimas Semanas): {metrics['recent_trend_growth']:.2%}"
    )
    print(f"Volume Atual de Vendas: R$ {weekly_sales['sell_out_valor'].iloc[-1]:,.2f}")
    print(f"Pico de Vendas Projetado: R$ {predictions['demanda_projetada'].max():,.2f}\n")
    print("DIRETRIZES DE PLANO DE AÇÃO:")
    print(f"👉 [Curto Prazo]: {strategic_plans['curto_prazo'][0]}")
    print(f"👉 [Médio Prazo]: {strategic_plans['medio_prazo'][0]}")
    print("==================================================")
