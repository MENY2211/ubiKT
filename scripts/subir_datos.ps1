# Sube los datos locales a S3. Requiere AWS CLI configurado.
param([string]$Bucket = "ubikt-datos")
aws s3 sync .\data\raw "s3://$Bucket/raw/"