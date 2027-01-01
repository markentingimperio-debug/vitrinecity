# Estoque de páginas prontas — regra de fluxo (Ricardo, 2027-01-01)

Ideia do Ricardo: manter MILHARES de páginas prontas em estoque (produzidas e aprovadas, NÃO publicadas) e publicar dosando pela velocidade que o Google indexa — assim a indexação nunca para e o Google não trava por excesso de URL nova de uma vez.

## Arquitetura
1. PRODUÇÃO contínua (sem teto de produção): APIs DeepSeek+OpenAI geram a partir da fila do Radar (59.304 temas). Teto de 500/dia vale só pra PUBLICAÇÃO.
2. QC + simulador de objeções acontecem NO ESTOQUE: página só entra no estoque APROVADA (duplicado × sitemap, profundidade, links internos, foto da seção).
3. PUBLICAÇÃO dosada: a cada dia, soltar do estoque a quantidade que o GSC mostrar que o Google absorveu (crescimento das indexadas × estoque de "rastreadas, não indexadas"). Baseline 31/12: 2.392 indexadas × 2.062 rastreadas-não-indexadas. Reavaliação formal: 04/01/2027.
4. Placar sempre separado: produzido × em estoque × publicado × indexado.

## Exceções (não estocam)
- Atualidades/notícias e conteúdo de data (santo do dia, virada, safra): publica direto ou vai pro blog no dia — estocado perde o timing.
- Correções de páginas já publicadas: direto.

## Estoque inicial (01/01/2027)
- 86 textos aprovados do dia 1 + 150 dos lotes R4–R6 (staged em producao-radar/) = 236 prontos aguardando QC final/simulador.
- Fila bruta: 59.304 temas do Radar.
