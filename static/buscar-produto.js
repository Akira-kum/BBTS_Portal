/**
 * Script para integração do scraping de produtos com o front-end
 * Gerencia a busca, exibição de loading e apresentação do PDF
 */

// Aguarda o DOM carregar completamente
document.addEventListener('DOMContentLoaded', function() {
  const formBuscarProduto = document.getElementById('form-buscar-produto');
  const resultadoDiv = document.getElementById('resultado-produto');
  
  if (formBuscarProduto) {
    formBuscarProduto.addEventListener('submit', handleBuscarProduto);
  }
});

/**
 * Handler principal para busca de produtos
 */
async function handleBuscarProduto(event) {
  event.preventDefault();
  
  const produtoBusca = document.getElementById('produto-busca').value.trim();
  const resultadoDiv = document.getElementById('resultado-produto');
  
  // Validação básica
  if (!produtoBusca) {
    exibirMensagem('warning', 'Atenção', 'Por favor, digite o nome do produto');
    return;
  }
  
  if (produtoBusca.length < 2) {
    exibirMensagem('warning', 'Atenção', 'Digite pelo menos 2 caracteres');
    return;
  }
  
  // Exibe loading
  exibirLoading('Buscando produtos no KaBuM...');
  
  try {
    // Faz requisição ao backend
    const response = await fetch('/scraping-produto', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        produto: produtoBusca
      })
    });
    
    // Se a resposta for um PDF
    if (response.ok && response.headers.get('content-type')?.includes('application/pdf')) {
      const blob = await response.blob();
      const pdfUrl = URL.createObjectURL(blob);
      
      // Exibe o PDF na página
      exibirPDF(pdfUrl, produtoBusca);
      
      console.log('[SUCCESS] PDF gerado com sucesso:', produtoBusca);
      return;
    }
    
    // Se a resposta for JSON (erro)
    const data = await response.json();
    
    if (!response.ok) {
      exibirMensagem('error', 'Erro ao buscar produtos', data.erro || 'Erro desconhecido');
      console.error('[ERROR] Erro no scraping:', data);
      return;
    }
    
  } catch (error) {
    console.error('[ERROR] Erro na requisição:', error);
    
    if (error.name === 'TypeError' && error.message.includes('Failed to fetch')) {
      exibirMensagem('error', 'Erro de Conexão', 'Não foi possível conectar ao servidor. Verifique se o servidor está rodando.');
    } else {
      exibirMensagem('error', 'Erro Inesperado', 'Ocorreu um erro ao processar sua solicitação. Tente novamente.');
    }
  }
}

/**
 * Exibe mensagem de loading durante o processamento
 */
function exibirLoading(mensagem) {
  const resultadoDiv = document.getElementById('resultado-produto');
  resultadoDiv.innerHTML = `
    <div class="info-message" style="grid-column: 1 / -1; background:#e3f2fd; border:2px solid #2196f3;">
      <div style="display: flex; align-items: center; justify-content: center; gap: 15px; margin-bottom: 15px;">
        <i class="fas fa-spinner fa-spin" style="color:#1976d2; font-size: 3rem;"></i>
      </div>
      <h2 style="color:#1976d2; margin-bottom: 10px;">Processando sua busca</h2>
      <p style="color:#0d47a1; margin-bottom: 15px;">${mensagem}</p>
      <div style="background:white; padding:15px; border-radius:10px; margin-top:20px;">
        <p style="color:#666; font-size:14px; margin:0;">
          <i class="fas fa-info-circle"></i> Este processo pode levar alguns segundos...
        </p>
        <p style="color:#666; font-size:12px; margin:10px 0 0 0;">
          Estamos coletando dados em tempo real do site KaBuM
        </p>
      </div>
    </div>
  `;
}

/**
 * Exibe o PDF gerado na página
 */
function exibirPDF(pdfUrl, termoBusca) {
  const resultadoDiv = document.getElementById('resultado-produto');
  resultadoDiv.innerHTML = `
    <div style="grid-column: 1 / -1;">
      <div class="info-message" style="background:#d4edda; border:2px solid #28a745; margin-bottom: 20px;">
        <i class="fas fa-check-circle" style="color:#155724; font-size: 3rem;"></i>
        <h2 style="color:#155724; margin-bottom: 10px;">Scraping Concluído com Sucesso!</h2>
        <p style="color:#155724; margin-bottom: 20px;">
          Encontramos produtos relacionados a "<strong>${termoBusca}</strong>"
        </p>
        
        <div style="display: flex; gap: 15px; justify-content: center; flex-wrap: wrap;">
          <a href="${pdfUrl}" target="_blank" class="btn-pdf" style="
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 15px 30px;
            background: linear-gradient(135deg, #1a4b8e 0%, #2c5aa0 100%);
            color: white;
            text-decoration: none;
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.3s;
            box-shadow: 0 5px 15px rgba(26, 75, 142, 0.3);
          " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 8px 20px rgba(26, 75, 142, 0.4)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 5px 15px rgba(26, 75, 142, 0.3)'">
            <i class="fas fa-external-link-alt"></i> Abrir em Nova Aba
          </a>
          
          <a href="${pdfUrl}" download="relatorio_${termoBusca.replace(/\s+/g, '_')}.pdf" class="btn-pdf" style="
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 15px 30px;
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            text-decoration: none;
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.3s;
            box-shadow: 0 5px 15px rgba(40, 167, 69, 0.3);
          " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 8px 20px rgba(40, 167, 69, 0.4)'" 
             onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 5px 15px rgba(40, 167, 69, 0.3)'">
            <i class="fas fa-download"></i> Baixar PDF
          </a>
        </div>
      </div>
      
      <div style="background: white; border-radius: 20px; padding: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.1);">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 15px; padding-bottom: 15px; border-bottom: 2px solid #f0f0f0;">
          <h3 style="margin: 0; color: #333; display: flex; align-items: center; gap: 10px;">
            <i class="fas fa-file-pdf" style="color: #dc3545;"></i> 
            Visualização do Relatório
          </h3>
          <button onclick="document.getElementById('form-buscar-produto').reset(); document.getElementById('resultado-produto').innerHTML=''; document.getElementById('produto-busca').focus();" style="
            padding: 10px 20px;
            background: #6c757d;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-weight: 600;
            transition: all 0.3s;
          " onmouseover="this.style.background='#5a6268'" onmouseout="this.style.background='#6c757d'">
            <i class="fas fa-search"></i> Nova Busca
          </button>
        </div>
        
        <iframe 
          src="${pdfUrl}#toolbar=1&navpanes=1&scrollbar=1" 
          style="
            width: 100%; 
            height: 800px; 
            border: none; 
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
          "
          title="Relatório de Produtos - ${termoBusca}"
        ></iframe>
        
        <div style="margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 10px; text-align: center;">
          <p style="color: #666; font-size: 14px; margin: 0;">
            <i class="fas fa-lightbulb" style="color: #ffc107;"></i>
            <strong>Dica:</strong> Você pode usar os controles do visualizador PDF para navegar, fazer zoom e imprimir o documento.
          </p>
        </div>
      </div>
    </div>
  `;
}

/**
 * Exibe mensagens de feedback para o usuário
 */
function exibirMensagem(tipo, titulo, mensagem) {
  const resultadoDiv = document.getElementById('resultado-produto');
  
  const configs = {
    warning: {
      bg: '#fff3cd',
      border: '#ffc107',
      icon: 'exclamation-triangle',
      iconColor: '#856404',
      textColor: '#856404'
    },
    error: {
      bg: '#f8d7da',
      border: '#dc3545',
      icon: 'times-circle',
      iconColor: '#721c24',
      textColor: '#721c24'
    },
    info: {
      bg: '#d1ecf1',
      border: '#17a2b8',
      icon: 'info-circle',
      iconColor: '#0c5460',
      textColor: '#0c5460'
    }
  };
  
  const config = configs[tipo] || configs.info;
  
  resultadoDiv.innerHTML = `
    <div class="info-message" style="grid-column: 1 / -1; background:${config.bg}; border:2px solid ${config.border};">
      <i class="fas fa-${config.icon}" style="color:${config.iconColor}; font-size: 3rem;"></i>
      <h2 style="color:${config.textColor}; margin-top: 15px;">${titulo}</h2>
      <p style="color:${config.textColor};">${mensagem}</p>
    </div>
  `;
}
