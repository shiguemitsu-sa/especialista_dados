-- Calculando indicadores de Giro e Cobertura (DOH)
WITH SalesSummary AS (
    SELECT 
        canal_nome,
        produto_sk,
        SUM(venda_valor_sellout) AS total_sellout,
        AVG(estoque_qtd) AS estoque_medio,
        -- Cálculo de Venda Média Diária (VMD) nos últimos 30 dias
        SAFE_DIVIDE(SUM(venda_valor_sellout), 30) AS vmd
    FROM `gcp-projeto-boticario.comercial_b2b.vendas_consolidado`
    WHERE data_referencia >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
    GROUP BY 1, 2
)
SELECT 
    *,
    -- Days on Hand: Quantos dias o estoque atual suporta
    SAFE_DIVIDE(estoque_medio, vmd) AS doh_cobertura,
    -- Identificação de Ruptura (Out-of-stock)
    CASE WHEN estoque_medio = 0 THEN 'Ruptura' ELSE 'Abastecido' END AS status_abastecimento
FROM SalesSummary
ORDER BY canal_nome, doh_cobertura DESC;
