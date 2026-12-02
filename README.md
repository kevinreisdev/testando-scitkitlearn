# 📈 Previsão de Vendas

Aplicação web para prever vendas mensais a partir de um arquivo CSV, usando regressão linear.
Construída com **Streamlit**, **pandas**, **NumPy** e **scikit-learn**, com deploy no **Render**.

🔗 **Demo:** https://previsao-vendas.onrender.com <!-- troque pela URL do seu serviço -->

---

## ✨ Funcionalidades

- Upload de CSV com histórico de vendas por mês
- Detecção automática de separador (`,` ou `;`)
- Validação das colunas e limpeza de valores inválidos
- Previsão de 1 a 24 meses à frente
- Métricas do modelo: R², erro médio absoluto (MAE) e tendência mensal
- Gráfico com dados reais, ajuste do modelo e previsão
- Download da previsão em CSV e de um arquivo de exemplo

---

## 🗂️ Estrutura do projeto

```
previsao-vendas/
├── app.py              # Interface Streamlit
├── model.py            # Lógica de dados e ML (independente da UI)
├── test_model.py       # Teste local rápido do modelo
├── data/
│   └── vendas.csv      # Dados de exemplo
├── requirements.txt    # Dependências
├── render.yaml         # Configuração de deploy no Render
└── .gitignore
```

---

## 📄 Formato do CSV

O arquivo precisa ter as colunas `vendas` e `mes` (a ordem não importa), com pelo menos 3 linhas válidas:

```csv
vendas,mes
100,1
200,2
300,3
400,4
500,5
600,6
700,7
800,8
```

- Os nomes das colunas não diferenciam maiúsculas de minúsculas.
- Linhas com valores não numéricos são descartadas automaticamente.

---

## 🚀 Como rodar localmente

**Pré-requisito:** Python 3.10 ou superior.

```bash
# 1. Clonar o repositório
git clone https://github.com/SEU_USUARIO/previsao-vendas.git
cd previsao-vendas

# 2. Instalar as dependências
pip install -r requirements.txt

# 3. Rodar o teste do modelo
python test_model.py

# 4. Iniciar a aplicação
python -m streamlit run app.py
```

Acesse em **http://localhost:8501**.

> 💡 Se o `pip` exibir o erro *externally managed environment* (comum em Linux/macOS),
> use `pip install --user -r requirements.txt`.

---

## ☁️ Deploy no Render

O repositório já inclui o `render.yaml`, então o deploy é automático:

1. Faça o push do projeto para o GitHub.
2. No [Render](https://render.com), clique em **New → Blueprint**.
3. Conecte o repositório e confirme.

Pronto. A cada `git push` na branch `main`, o Render refaz o deploy.

<details>
<summary>Configuração manual (sem Blueprint)</summary>

Em **New → Web Service**, use:

| Campo | Valor |
|---|---|
| Runtime | Python |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true` |
| Variável de ambiente | `PYTHON_VERSION = 3.12.7` |

</details>

> ⏳ No plano gratuito o serviço hiberna após um período sem acesso; o primeiro carregamento depois disso pode levar alguns segundos.

---

## 🧠 Como o modelo funciona

O app treina uma **regressão linear** (`sklearn.linear_model.LinearRegression`) com o mês como variável de entrada:

```
vendas = coeficiente × mês + intercepto
```

Depois projeta os valores para os meses seguintes ao último mês do arquivo.
Com os dados de exemplo, o modelo encontra `vendas = 100 × mês`, com R² = 1,0, e prevê 900 vendas para o mês 9.

**Limitações:** a regressão linear captura apenas a tendência geral. Para dados com sazonalidade
(ex.: picos em datas comemorativas), considere adicionar features de mês do ano ou testar modelos
como `RandomForestRegressor`, alterando apenas o `model.py`.

---

## 🛠️ Stack

| Tecnologia | Uso |
|---|---|
| Streamlit | Interface web |
| pandas | Leitura e tratamento do CSV |
| NumPy | Operações numéricas |
| scikit-learn | Modelo de regressão e métricas |
| Render | Hospedagem |

---

## 📝 Licença

Distribuído sob a licença MIT. Sinta-se livre para usar e modificar.