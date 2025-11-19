# ML Pipeline Stub

Este diretório concentra materiais para futuras iniciativas de machine learning.

## Objetivos Futuros
- Consolidar mensagens e eventos no datalake (bronze ? silver ? gold).
- Preparar features (frequencia de sintomas, gatilhos de alerta, etc.).
- Treinar modelos de recomendacao/alerta para o agente.
- Exportar modelos em formato adequado (ex.: ONNX, pickle) e servir via endpoint dedicado.

## Proximos passos sugeridos
1. Implementar ETL em scripts/etl/prepare_dataset.py para gerar datasets.
2. Conectar a um orquestrador (Airflow, Kubeflow Pipelines, Prefect).
3. Adicionar testes unitarios para garantir consistencia dos dados.
4. Avaliar infraestrutura (GPU/CPU) conforme os modelos escolhidos.
