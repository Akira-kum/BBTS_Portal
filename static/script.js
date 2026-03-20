/**
 * Função assíncrona para gerar relatórios de licitações.
 * Ela coleta os dados dos filtros, envia para o backend e exibe os resultados na tela.
 * 'async' permite o uso de 'await' para lidar com operações que levam tempo (como chamadas de rede).
 */
async function gerarRecomendacao() {
  // Seleciona o botão e a div de resultados no DOM (Document Object Model).
  const btn = document.querySelector(".btn-recomendacao");
  const resultadoDiv = document.querySelector(".licitacoes-resultado");

  // Coleta os valores dos campos de filtro do formulário.
  const palavraChave = document.getElementById('palavraChave').value;
  const modalidadeSelecionada = document.getElementById('modalidade').value;
  const ufSelecionada = document.getElementById('ufs').value;

  // Converte a string da modalidade em flags booleanas (verdadeiro/falso).
  // Isso é útil se o backend espera um formato booleano para os filtros.
  const filtroPresencial = (modalidadeSelecionada === 'Pregão - Presencial');
  const filtroEletronico = (modalidadeSelecionada === 'Pregão - Eletrônico');

  // Fornece feedback visual ao usuário: desabilita o botão e muda o texto.
  btn.disabled = true;
  btn.textContent = "Gerando...";

  // Bloco 'try...catch' para tratamento de erros. Se algo falhar dentro do 'try', o 'catch' é executado.
  try {
    // 'await' pausa a execução da função até que a chamada de rede ('fetch') seja concluída.
    // 'fetch' faz a requisição para o endpoint '/executar-automacao' do backend.
    const response = await fetch("/executar-automacao", {
      method: "POST", // Método da requisição: POST, para enviar dados.
      headers: { "Content-Type": "application/json" }, // Informa ao servidor que estamos enviando dados em formato JSON.
      // Corpo da requisição: converte o objeto JavaScript com os filtros para uma string JSON.
      body: JSON.stringify({
        palavra_chave: palavraChave,
        filtro_presencial: filtroPresencial,
        filtro_eletronico: filtroEletronico,
        uf: ufSelecionada,
        modalidade: modalidadeSelecionada
      })
    });

    // Converte a resposta do servidor (que está em JSON) para um objeto JavaScript.
    const data = await response.json();
    // Verifica se há resultados
    if (!data.resultado || data.resultado.length === 0) {
      resultadoDiv.innerHTML = `
        <h3>Licitações Encontradas:</h3>
        <p style="color: orange;">Nenhuma licitação encontrada com os filtros informados.</p>
      `;
      btn.disabled = false;
      btn.textContent = "Gerar Relatórios";
      return; // Interrompe a função aqui
    }
    // Limpa a área de resultados e adiciona um novo título.
    resultadoDiv.innerHTML = `<h3>Licitações Encontradas:</h3>`;
    // Cria um novo container para os cards de resultados.
    const containerCards = document.createElement("div");
    containerCards.classList.add("cards-container");

    // Itera sobre cada 'licitacao' no array 'resultado' recebido do backend.
    data.resultado.forEach((licitacao) => {
      const card = document.createElement("div"); // Cria um elemento <div> para o card.
      card.classList.add("card"); // Adiciona a classe CSS 'card'.
      // Preenche o conteúdo do card com os dados da licitação usando template literals (crases ``).
      card.innerHTML = `
        <div class="card-content">
          <h3><i class="fas fa-file-contract"></i> Edital nº ${licitacao.edital}</h3>
          <p><strong>Id contratação PNCP:</strong> ${licitacao.id_pncp}</p>
          <p><strong>Modalidade:</strong> ${licitacao.modalidade}</p>
          <p><strong>Última Atualização:</strong> ${licitacao.atualizacao}</p>
          <p><strong>Órgão:</strong> ${licitacao.orgao}</p>
          <p><strong>Local:</strong> ${licitacao.local}</p>
          <p><strong>Objeto:</strong> ${licitacao.objeto}</p>
        </div>
      `;
      // Adiciona o card recém-criado ao container de cards.
      containerCards.appendChild(card);
    });

    // Adiciona o container com todos os cards na área de resultados da página.
    resultadoDiv.appendChild(containerCards);

  } catch (error) {
    // Se ocorrer um erro de rede ou na lógica do 'try', exibe uma mensagem de erro na página.
    resultadoDiv.innerHTML = "<p style='color:red;'>Erro ao executar automação. Verifique o console para mais detalhes.</p>";
    // E também exibe o erro técnico no console do navegador para depuração.
    console.error("Erro detalhado:", error);
  }

  // Independentemente de sucesso ou falha, reabilita o botão e restaura o texto original.
  btn.disabled = false;
  btn.textContent = "Gerar Relatórios";
}


/**
 * Função assíncrona para gerar recomendações usando IA.
 * Ela chama um endpoint específico do backend e exibe a resposta, que se espera ser em formato Markdown.
 */
async function gerarRecomendacaoIA() {
  const btn = document.querySelector(".btn-relatorio");
  const resultadoDiv = document.querySelector(".licitacoes-resultado");

  btn.disabled = true;
  btn.textContent = "Gerando...";

  try {
    // Chama o endpoint de recomendação de IA.
    const response = await fetch("/executar-recomendacao-ia", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}) // Envia um corpo vazio se nenhum filtro for necessário.
    });
    const data = await response.json();

    // Usa a biblioteca 'marked' para converter a resposta (em Markdown) para HTML.
    const htmlFormatado = marked.parse(data.resultado);
    // Exibe o HTML formatado na área de resultados.
    resultadoDiv.innerHTML = `
      <h3>Recomendações com IA:</h3>
      <div class="texto-formatado">${htmlFormatado}</div>
    `;
  } catch (error) {
    resultadoDiv.innerHTML = "<p style='color:red;'>Erro ao gerar recomendação IA.</p>";
    console.error(error);
  }

  btn.disabled = false;
  btn.textContent = "Gerar Recomendação IA";
}

/**
 * Ponto de atenção: Este listener está configurado para o evento 'submit' do formulário.
 * No entanto, não há um botão type="submit" no formulário.
 * Isso significa que esta função só será chamada se o usuário pressionar 'Enter' dentro de um campo de texto do formulário.
 * A lógica aqui é muito parecida com a da função gerarRecomendacao, mas chama um endpoint diferente.
 */
document.getElementById("form-filtros").addEventListener("submit", async function (event) {
  // Impede o comportamento padrão do formulário, que é recarregar a página.
  event.preventDefault();

  const palavraChave = document.getElementById("palavraChave").value; // Usa 'palavraChave' que é o ID correto.
  const modalidade = document.getElementById("modalidade").value;

  const dados = {
    palavra_chave: palavraChave,
    modalidade: modalidade
  };

  try {
    // Chama um terceiro endpoint, específico para a filtragem do formulário.
    const response = await fetch("/filtrar-licitacoes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dados)
    });

    const data = await response.json();
    console.log("Resultado do filtro:", data); // Mostra o resultado no console.

    // O resto da lógica é idêntico ao de 'gerarRecomendacao', exibindo os resultados em cards.
    const resultadoDiv = document.querySelector(".licitacoes-resultado");
    resultadoDiv.innerHTML = `<h3>Resultados filtrados:</h3>`;

    const containerCards = document.createElement("div");
    containerCards.classList.add("cards-container");

    data.resultado.forEach((licitacao) => {
      const card = document.createElement("div");
      card.classList.add("card");
      card.innerHTML = `
        <div class="card-content">
          <h3><i class="fas fa-file-contract"></i> Edital nº ${licitacao.edital}</h3>
          <p><strong>Id contratação PNCP:</strong> ${licitacao.id_pncp}</p>
          <p><strong>Modalidade:</strong> ${licitacao.modalidade}</p>
          <p><strong>Última Atualização:</strong> ${licitacao.atualizacao}</p>
          <p><strong>Órgão:</strong> ${licitacao.orgao}</p>
          <p><strong>Local:</strong> ${licitacao.local}</p>
          <p><strong>Objeto:</strong> ${licitacao.objeto}</p>
        </div>
      `;
      containerCards.appendChild(card);
    });

    resultadoDiv.appendChild(containerCards);

  } catch (error) {
    console.error("Erro ao aplicar filtros:", error);
  }
});

/**
 * Função para cadastrar fornecedor.
 * Captura os dados do formulário e envia para o backend via POST.
 */
const formCadastroFornecedor = document.getElementById("form-cadastro-fornecedor");

if (formCadastroFornecedor) {
  formCadastroFornecedor.addEventListener("submit", async function (event) {
    // Previne o comportamento padrão do formulário (recarregar a página)
    event.preventDefault();

  // Captura os valores dos campos
  const nome = document.getElementById("nomeEmpresa").value.trim();
  const cnpj = document.getElementById("cnpj").value.trim();
  const email = document.getElementById("emailFornecedor").value.trim();
  const telefone = document.getElementById("telefoneFornecedor").value.trim();

  // Div para exibir mensagens de feedback
  const mensagemDiv = document.getElementById("mensagem-cadastro");
  const btnSubmit = event.target.querySelector('button[type="submit"]');

  // Feedback visual: desabilita botão e mostra que está processando
  btnSubmit.disabled = true;
  btnSubmit.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Enviando...';

  try {
    // Envia os dados para o backend
    const response = await fetch("/cadastro-fornecedor", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nome: nome,
        cnpj: cnpj,
        email: email,
        telefone: telefone
      })
    });

    const data = await response.json();

    // Exibe mensagem de sucesso ou erro
    if (response.ok) {
      mensagemDiv.style.display = "block";
      mensagemDiv.style.backgroundColor = "#d4edda";
      mensagemDiv.style.color = "#155724";
      mensagemDiv.innerHTML = `<i class="fas fa-check-circle"></i> ${data.mensagem}`;
      
      // Limpa o formulário após sucesso
      event.target.reset();
    } else {
      mensagemDiv.style.display = "block";
      mensagemDiv.style.backgroundColor = "#f8d7da";
      mensagemDiv.style.color = "#721c24";
      mensagemDiv.innerHTML = `<i class="fas fa-exclamation-triangle"></i> ${data.erro}`;
    }

    // Remove a mensagem após 5 segundos
    setTimeout(() => {
      mensagemDiv.style.display = "none";
    }, 5000);

  } catch (error) {
    mensagemDiv.style.display = "block";
    mensagemDiv.style.backgroundColor = "#f8d7da";
    mensagemDiv.style.color = "#721c24";
    mensagemDiv.innerHTML = `<i class="fas fa-exclamation-triangle"></i> Erro ao cadastrar fornecedor. Tente novamente.`;
    console.error("Erro ao cadastrar fornecedor:", error);
  }

    // Restaura o botão
    btnSubmit.disabled = false;
    btnSubmit.innerHTML = '<i class="fas fa-paper-plane"></i> Enviar Cadastro';
  });
}

/**
 * Função para buscar fornecedores por CNPJ ou Nome.
 * Envia o termo de busca para o backend e exibe os resultados.
 */
// Verifica se o formulário existe antes de adicionar o listener
const formBuscarFornecedor = document.getElementById("form-buscar-fornecedor");

console.log('Formulário buscar fornecedor encontrado:', formBuscarFornecedor); // Debug

if (formBuscarFornecedor) {
  console.log('Adicionando event listener ao formulário de busca'); // Debug
  formBuscarFornecedor.addEventListener("submit", async function (event) {
    console.log('=== EVENTO SUBMIT DISPARADO ==='); // Debug
    event.preventDefault();

    const termoBusca = document.getElementById("termo-busca-fornecedor").value.trim();
    const resultadoDiv = document.getElementById("resultado-busca-fornecedor");
    const btnSubmit = event.target.querySelector('button[type="submit"]');

    console.log('Buscando fornecedor:', termoBusca); // Debug

    // Validação
    if (!termoBusca) {
    resultadoDiv.innerHTML = `
      <div style="background:#fff3cd; border-radius:10px; padding:30px; text-align:center; grid-column:1/-1; border:1px solid #ffc107;">
        <i class="fas fa-exclamation-triangle" style="font-size:3rem; color:#856404; margin-bottom:15px;"></i>
        <p style="color:#856404; font-size:1.1rem; font-weight:600;">Digite um termo para buscar</p>
      </div>
    `;
    return;
  }

  // Feedback visual
  btnSubmit.disabled = true;
  btnSubmit.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Buscando...';

  try {
    const response = await fetch("/buscar-fornecedor", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ termo_busca: termoBusca })
    });

    console.log('Response status:', response.status); // Debug
    const data = await response.json();
    console.log('Data received:', data); // Debug

    // Limpa a área de resultados
    resultadoDiv.innerHTML = '';

    if (response.ok && data.fornecedores && data.fornecedores.length > 0) {
      console.log('Fornecedores encontrados:', data.fornecedores.length); // Debug
      // Exibe os fornecedores encontrados
      data.fornecedores.forEach(fornecedor => {
        const card = document.createElement("div");
        card.style.cssText = "background:#fff; border-radius:10px; box-shadow:0 3px 8px rgba(0,0,0,0.1); padding:20px;";
        
        // Formata a data de cadastro
        let dataCadastro = "N/A";
        if (fornecedor.data_cadastro) {
          const data = new Date(fornecedor.data_cadastro);
          dataCadastro = data.toLocaleDateString('pt-BR');
        }

        card.innerHTML = `
          <h3 style="color:#1a4b8e; font-size:1.2rem; margin-bottom:10px;">
            <i class="fas fa-building"></i> ${fornecedor.nome}
          </h3>
          <p><strong>CNPJ:</strong> ${fornecedor.cnpj}</p>
          <p><strong>E-mail:</strong> ${fornecedor.email}</p>
          <p><strong>Telefone:</strong> ${fornecedor.telefone}</p>
          <p><strong>Data de Cadastro:</strong> ${dataCadastro}</p>
          <p style="margin-top:10px;"><span style="color:#28a745; font-weight:600;"><i class="fas fa-check-circle"></i> Cadastrado</span></p>
        `;
        
        resultadoDiv.appendChild(card);
      });
    } else {
      // Nenhum fornecedor encontrado
      resultadoDiv.innerHTML = `
        <div style="background:#fff3cd; border-radius:10px; padding:30px; text-align:center; grid-column:1/-1; border:1px solid #ffc107;">
          <i class="fas fa-exclamation-triangle" style="font-size:3rem; color:#856404; margin-bottom:15px;"></i>
          <p style="color:#856404; font-size:1.1rem; font-weight:600;">Nenhum fornecedor encontrado</p>
          <p style="color:#856404; margin-top:10px;">Tente buscar por outro CNPJ ou nome</p>
        </div>
      `;
    }

  } catch (error) {
    console.error("Erro ao buscar fornecedor:", error);
    resultadoDiv.innerHTML = `
      <div style="background:#f8d7da; border-radius:10px; padding:30px; text-align:center; grid-column:1/-1; border:1px solid #dc3545;">
        <i class="fas fa-times-circle" style="font-size:3rem; color:#721c24; margin-bottom:15px;"></i>
        <p style="color:#721c24; font-size:1.1rem; font-weight:600;">Erro ao buscar fornecedores</p>
        <p style="color:#721c24; margin-top:10px;">Tente novamente mais tarde</p>
      </div>
    `;
  }

    // Restaura o botão
    btnSubmit.disabled = false;
    btnSubmit.innerHTML = '<i class="fas fa-search"></i> Pesquisar';
  });
}
