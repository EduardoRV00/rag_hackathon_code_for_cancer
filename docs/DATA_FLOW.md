# Fluxo de Dados

1. **Aplicacao** registra mensagens e eventos via services/datalake.py.
2. Arquivos sao armazenados localmente em datalake/bronze/ (placeholder).
3. Scripts ETL devem mover dados para silver e gold.
4. Pipeline ML (em ml/) consumira dados refinados para treinar modelos.
5. Modelos futuros podem ser versionados e servidos via endpoint dedicado ou batch scoring.

## TODO
- Implementar serializacao em JSON (ou Parquet) nos logs.
- Conectar com armazenamento real (S3/MinIO) e orquestrador de pipelines.
- Adicionar metadados de qualidade e auditoria.
