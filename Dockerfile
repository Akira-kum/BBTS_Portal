# Usamos a imagem oficial do Playwright que já tem Python e navegadores
FROM mcr.microsoft.com/playwright/python:v1.51.0-jammy

# Define o diretório de trabalho
WORKDIR /app

# Copia os requisitos primeiro para aproveitar o cache do Docker
COPY requirements.txt .

# Instala as dependências do Python
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código do projeto
COPY . .

# Expõe a porta que o Flask usa
EXPOSE 5001

# Variável de ambiente para garantir que o output do Python seja enviado direto para o terminal
ENV PYTHONUNBUFFERED=1

# Comando para iniciar a aplicação
CMD ["python", "app.py"]