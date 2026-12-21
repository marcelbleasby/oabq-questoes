"""
Seeds: Tópicos oficiais das 20 disciplinas do 48º Exame de Ordem Unificado (OAB/FGV)
e questões exemplo inéditas no padrão da banca FGV (4 alternativas A, B, C e D).
"""
import argparse
from sqlalchemy import text
from database import engine, init_db, SessionLocal
from models import Topico, Questao, Alternativa, Referencia, AreaConhecimento, NivelDificuldade
from edital_oab import TOPICOS_EDITAL_OAB, EDITAL_INFO


QUESTOES_EXEMPLO = [
    {
        "vinheta": "Prerrogativas profissionais — Inviolabilidade do escritório de advocacia",
        "enunciado": (
            "Marina, advogada regularmente inscrita na OAB, teve seu escritório profissional alvo de mandado de busca e apreensão "
            "expedido por juiz criminal em investigação na qual apenas um de seus clientes, empresário do ramo de transportes, "
            "figura como investigado por suposta fraude fiscal, não havendo qualquer indício de autoria ou participação de Marina "
            "no delito apurado. Diante dessa situação hipotética, à luz do Estatuto da Advocacia e da OAB (Lei nº 8.906/1994), "
            "assinale a afirmativa correta."
        ),
        "area": AreaConhecimento.ETICA_OAB,
        "nivel": NivelDificuldade.MEDIO,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "Nos termos do art. 7º, §§ 6º e 6º-I, da Lei nº 8.906/1994 (incluído pela Lei nº 14.365/2022), a quebra da inviolabilidade "
            "do escritório de advocacia exige indícios de autoria e materialidade da prática de crime por parte do próprio advogado, "
            "sendo expressamente vedada a apreensão de documentos, mídias e objetos pertencentes a clientes do advogado averiguado "
            "ou a busca fundada unicamente na investigação de cliente."
        ),
        "topicos": ["Atividade de Advocacia, Direitos e Prerrogativas"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "A medida é válida, desde que cumprida na presença de representante da OAB, podendo alcançar documentos exclusivos do cliente investigado.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "A medida é ilegal, pois a quebra da inviolabilidade do escritório pressupõe presentes indícios de autoria e materialidade da prática de crime pela própria advogada.",
                "is_correta": True,
            },
            {
                "letra": "C",
                "texto": "A medida é válida mesmo sem representante da OAB, bastando que a autoridade policial comunique a Seccional em até 24 horas após a diligência.",
                "is_correta": False,
            },
            {
                "letra": "D",
                "texto": "A medida somente seria cabível se decretada diretamente por Tribunal de Justiça ou Tribunal Regional Federal, em razão de prerrogativa de foro profissional.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Lei nº 8.906/1994 (Estatuto da Advocacia e da OAB)", "autores": "Art. 7º, II, §§ 6º e 6º-I"},
        ],
    },
    {
        "vinheta": "Incompatibilidades e impedimentos para o exercício da advocacia",
        "enunciado": (
            "Henrique, bacharel em Direito aprovado no Exame de Ordem, tomou posse recentemente como servidor efetivo ocupante do cargo "
            "de analista administrativo em uma autarquia estadual de trânsito, sem atribuições de direção, chefia ou poder de decisão "
            "sobre interesses de terceiros, nem função de lançamento ou arrecadação de tributos. Henrique deseja inscrever-se na OAB "
            "para exercer a advocacia privada nas horas vagas. Sobre a situação de Henrique, assinale a afirmativa correta."
        ),
        "area": AreaConhecimento.ETICA_OAB,
        "nivel": NivelDificuldade.FACIL,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "De acordo com o art. 30, inciso I, da Lei nº 8.906/1994, os servidores da administração direta, indireta e fundacional "
            "que não ocupem cargos ou funções incompatíveis (art. 28) possuem apenas impedimento parcial para exercer a advocacia "
            "contra a Fazenda Pública que os remunere ou à qual seja vinculada a entidade empregadora."
        ),
        "topicos": ["Incompatibilidades, Impedimentos e Honorários Advocatícios"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "Henrique está totalmente incompatibilizado com a advocacia, não podendo obter inscrição nos quadros da OAB.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "Henrique poderá inscrever-se na OAB, mas ficará impedido de advogar apenas contra a autarquia em que trabalha, podendo demandar contra o Estado a que ela se vincula.",
                "is_correta": False,
            },
            {
                "letra": "C",
                "texto": "Henrique poderá inscrever-se na OAB, ficando impedido de exercer a advocacia contra a Fazenda Pública que o remunera ou à qual seja vinculada a autarquia empregadora.",
                "is_correta": True,
            },
            {
                "letra": "D",
                "texto": "Henrique poderá exercer livremente a advocacia, inclusive contra o Estado e a autarquia, desde que fora de seu horário de expediente.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Lei nº 8.906/1994 (Estatuto da Advocacia e da OAB)", "autores": "Art. 30, I"},
        ],
    },
    {
        "vinheta": "Controle concentrado de constitucionalidade — Legitimidade ativa e pertinência temática",
        "enunciado": (
            "O Governador do Estado Alfa pretende ajuizar Ação Direta de Inconstitucionalidade (ADI) perante o Supremo Tribunal Federal "
            "para impugnar lei promulgada pelo Estado Beta que concede benefício fiscal unilateral de ICMS sem convênio celebrado no âmbito "
            "do CONFAZ, alegando prejuízo direto à arrecadação e à competitividade das empresas instaladas no Estado Alfa. "
            "Considerando a Constituição da República e a jurisprudência consolidada do STF, assinale a afirmativa correta."
        ),
        "area": AreaConhecimento.DIREITO_CONSTITUCIONAL,
        "nivel": NivelDificuldade.MEDIO,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "O Governador de Estado é legitimado especial (não universal) para a propositura de ADI (art. 103, V, da CF/88), "
            "devendo demonstrar pertinência temática — isto é, a repercussão do ato normativo impugnado sobre os interesses do seu Estado. "
            "O STF admite que Governador de um Estado impugne lei de outro Estado na 'guerra fiscal' do ICMS quando comprovada a afetação econômica."
        ),
        "topicos": ["Controle de Constitucionalidade e Súmula Vinculante"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "O Governador do Estado Alfa é legitimado universal, razão pela qual está dispensado de demonstrar pertinência temática para impugnar a lei do Estado Beta.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "O Governador do Estado Alfa não pode impugnar lei de outro ente federativo em nenhuma hipótese, cabendo apenas ao Procurador-Geral da República fazê-lo.",
                "is_correta": False,
            },
            {
                "letra": "C",
                "texto": "O Governador do Estado Alfa possui legitimidade ativa especial, podendo propor a ADI desde que demonstre a pertinência temática entre a norma do Estado Beta e os interesses do Estado Alfa.",
                "is_correta": True,
            },
            {
                "letra": "D",
                "texto": "A ação cabível perante o STF é exclusivamente a Arguição de Descumprimento de Preceito Fundamental (ADPF), por se tratar de norma estadual.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Constituição Federal de 1988 e Lei nº 9.868/1999", "autores": "Art. 103, V, da CF/88"},
        ],
    },
    {
        "vinheta": "Improbidade Administrativa — Elemento subjetivo após a Lei nº 14.230/2021",
        "enunciado": (
            "Carlos, servidor público municipal responsável pela gestão de frota, deixou de renovar tempestivamente, por comprovada "
            "desorganização e negligência, o seguro obrigatório de dois veículos oficiais, o que gerou prejuízo ao erário após uma colisão "
            "acidental. Não houve apropriação de valores nem intenção de favorecer terceiros ou lesar os cofres públicos. O Ministério Público "
            "estuda ajuizar ação de improbidade administrativa contra Carlos. À luz da Lei nº 8.429/1992, com a redação dada pela Lei nº 14.230/2021, "
            "assinale a afirmativa correta."
        ),
        "area": AreaConhecimento.DIREITO_ADMINISTRATIVO,
        "nivel": NivelDificuldade.FACIL,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "Com as alterações promovidas pela Lei nº 14.230/2021 na Lei nº 8.429/1992 (art. 1º, §§ 1º a 3º, e art. 10), foi extinta "
            "a modalidade culposa de ato de improbidade administrativa. Todas as tipologias (arts. 9º, 10 e 11) exigem conduta dolosa "
            "(vontade livre e consciente de alcançar o resultado ilícito tipificado), sem prejuízo de eventual responsabilização civil ou disciplinar."
        ),
        "topicos": ["Agentes Públicos, Improbidade Administrativa e Controle"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "Carlos responde por ato de improbidade administrativa que causa lesão ao erário, única modalidade que ainda admite punição a título de culpa grave.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "Carlos não praticou ato de improbidade administrativa, pois a configuração de qualquer modalidade de improbidade exige a comprovação de dolo específico.",
                "is_correta": True,
            },
            {
                "letra": "C",
                "texto": "Carlos praticou ato de improbidade que atenta contra os princípios da Administração Pública, bastando a violação objetiva ao dever de eficiência.",
                "is_correta": False,
            },
            {
                "letra": "D",
                "texto": "A ausência de dolo impede apenas a suspensão dos direitos políticos, mas autoriza a condenação por improbidade ao ressarcimento e multa civil.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Lei nº 8.429/1992 alterada pela Lei nº 14.230/2021", "autores": "Art. 1º, §§ 1º a 3º, e Art. 10"},
        ],
    },
    {
        "vinheta": "Direito Civil — Vícios redibitórios e prazos decadenciais",
        "enunciado": (
            "Fernanda adquiriu de Roberto, colecionador particular que não atua profissionalmente no comércio, um piano de cauda usado, "
            "mediante contrato civil de compra e venda. Quatro meses após a entrega do bem, durante apresentação musical, revelou-se grave "
            "defeito oculto estrutural na tábua harmônica, preexistente à venda e que só poderia ser conhecido mais tarde pelo uso contínuo, "
            "tornando o instrumento impróprio ao fim a que se destina. Considerando as regras do Código Civil sobre vícios redibitórios, "
            "assinale a afirmativa correta."
        ),
        "area": AreaConhecimento.DIREITO_CIVIL,
        "nivel": NivelDificuldade.DIFICIL,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "Trata-se de relação paritária regida pelo Código Civil (ambos particulares). Nos termos do art. 445, § 1º, do Código Civil, "
            "quando o vício, por sua natureza, só puder ser conhecido mais tarde, o prazo contar-se-á do momento em que dele tiver ciência, "
            "até o prazo máximo de 180 dias, em se tratando de bens móveis (para obter redibição ou abatimento no preço, no prazo de 30 dias da ciência)."
        ),
        "topicos": ["Teoria Geral dos Contratos: Formação, Vícios Redibitórios, Evicção e Extinção"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "O direito de Fernanda já decaiu, pois o prazo de trinta dias para bens móveis conta-se invariavelmente da entrega efetiva, ainda que o vício só possa ser conhecido mais tarde.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "Como o vício, por sua natureza, só pôde ser conhecido mais tarde, ele se manifestou dentro do limite máximo de cento e oitenta dias para bens móveis, contando-se da ciência o prazo para exercer as ações edilícias.",
                "is_correta": True,
            },
            {
                "letra": "C",
                "texto": "Aplica-se o prazo decadencial de noventa dias previsto no Código de Defesa do Consumidor, por se tratar de bem móvel durável.",
                "is_correta": False,
            },
            {
                "letra": "D",
                "texto": "Fernanda somente poderá pleitear o abatimento proporcional do preço se comprovar que Roberto conhecia o defeito oculto no momento da celebração.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Código Civil (Lei nº 10.406/2002)", "autores": "Arts. 441 a 445, § 1º"},
        ],
    },
    {
        "vinheta": "Processo Civil — Agravo de Instrumento e taxatividade mitigada",
        "enunciado": (
            "Em ação indenizatória pelo procedimento comum em trâmite na 2ª Vara Cível da Comarca de Curitiba, o juiz proferiu decisão "
            "interlocutória na fase de saneamento indeferindo o requerimento de gratuidade de justiça formulado pelo réu em sua contestação "
            "e determinando o recolhimento das custas da reconvenção. Inconformado, o advogado do réu pretende impugnar imediatamente "
            "essa decisão interlocutória. À luz do Código de Processo Civil de 2015, assinale a medida recursal cabível."
        ),
        "area": AreaConhecimento.DIREITO_PROCESSUAL_CIVIL,
        "nivel": NivelDificuldade.FACIL,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "O art. 1.015, inciso V, do CPC/2015 prevê expressamente o cabimento de Agravo de Instrumento contra decisões interlocutórias "
            "que versarem sobre rejeição do pedido de gratuidade da justiça ou acolhimento do pedido de sua revogação, no prazo de 15 dias úteis."
        ),
        "topicos": ["Teoria Geral dos Recursos e Recursos em Espécie no CPC"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "Não cabe recurso imediato, devendo a questão ser suscitada apenas em preliminar de futura apelação ou nas contrarrazões.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "Cabe Agravo de Instrumento, dirigido diretamente ao Tribunal competente, no prazo de quinze dias úteis.",
                "is_correta": True,
            },
            {
                "letra": "C",
                "texto": "Cabe Agravo Interno, dirigido ao próprio juízo de primeiro grau para reconsideração ou remessa ao colégio recursal.",
                "is_correta": False,
            },
            {
                "letra": "D",
                "texto": "Cabe Mandado de Segurança contra ato judicial, por inexistir previsão legal de recurso contra decisão que indefere gratuidade.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Código de Processo Civil (Lei nº 13.105/2015)", "autores": "Art. 1.015, V, e Art. 1.003, § 5º"},
        ],
    },
    {
        "vinheta": "Direito Penal — Desistência voluntária e arrependimento posterior",
        "enunciado": (
            "Lucas ingressou clandestinamente, durante a madrugada, em uma joalheria fechada, mediante rompimento de obstáculo, com a intenção "
            "de subtrair relógios de alto valor. Já no interior da loja e com três relógios guardados na mochila, sem que nenhum alarme tivesse "
            "soado ou qualquer pessoa se aproximado, Lucas refletiu sobre as consequências de seu ato, devolveu espontaneamente os relógios às "
            "vitrines e retirou-se do local. Identificado dias depois pelas câmeras internas, foi denunciado por furto qualificado tentado. "
            "Como advogado(a) de Lucas, assinale a tese jurídico-penal correta."
        ),
        "area": AreaConhecimento.DIREITO_PENAL,
        "nivel": NivelDificuldade.MEDIO,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "Pelo art. 15 do Código Penal, o agente que, voluntariamente, desiste de prosseguir na execução só responde pelos atos já praticados "
            "('ponte de ouro'). Embora não seja voluntária no sentido moral estrito exigido como espontaneidade, basta a voluntariedade (podia prosseguir, "
            "mas não quis). Assim, afasta-se a tentativa de furto, respondendo Lucas apenas pelos atos anteriores efetivamente típicos (como dano/violação de domicílio, se cabíveis)."
        ),
        "topicos": ["Teoria Geral do Delito: Tipicidade, Erro, Ilicitude, Culpabilidade e Iter Criminis"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "Configurou-se o arrependimento posterior, devendo a pena do furto qualificado tentado ser reduzida de um a dois terços.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "Houve desistência voluntária, razão pela qual fica afastada a tentativa de furto, respondendo Lucas somente pelos atos já praticados.",
                "is_correta": True,
            },
            {
                "letra": "C",
                "texto": "Caracterizou-se crime impossível por ineficácia absoluta do meio, impondo-se a absolvição integral de qualquer infração.",
                "is_correta": False,
            },
            {
                "letra": "D",
                "texto": "Trata-se de tentativa perfeita de furto qualificado, pois o ingresso no estabelecimento com rompimento de obstáculo já esgotou os atos executórios.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Código Penal (Decreto-Lei nº 2.848/1940)", "autores": "Art. 15"},
        ],
    },
    {
        "vinheta": "Processo Penal — Acordo de Não Persecução Penal (ANPP)",
        "enunciado": (
            "Rafael, primário e de bons antecedentes, confessou formal e circunstanciadamente, durante o inquérito policial, a prática do crime "
            "de estelionato simples (pena de 1 a 5 anos de reclusão e multa), cometido sem violência ou grave ameaça. Ao oferecer a denúncia, "
            "o Promotor de Justiça recusou-se a propor Acordo de Não Persecução Penal (ANPP). Intimada da recusa, a defesa técnica de Rafael "
            "deseja buscar a revisão dessa manifestação ministerial. Nos termos do art. 28-A do Código de Processo Penal, assinale a providência cabível."
        ),
        "area": AreaConhecimento.DIREITO_PROCESSUAL_PENAL,
        "nivel": NivelDificuldade.MEDIO,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "Conforme o art. 28-A, § 14, do Código de Processo Penal (incluído pela Lei nº 13.964/2019), no caso de recusa, por parte do "
            "Ministério Público, em propor o acordo de não persecução penal, o investigado poderá requerer a remessa dos autos a órgão superior "
            "do Ministério Público, na forma do art. 28 do CPP, não podendo o juiz impor ou oferecer diretamente o acordo."
        ),
        "topicos": ["Inquérito Policial, Acordo de Não Persecução Penal e Ação Penal"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "Requerer ao juiz da causa que proponha diretamente o ANPP em substituição ao Ministério Público, por se tratar de direito subjetivo do réu.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "Interpor Recurso em Sentido Estrito para o Tribunal de Justiça contra o ato ministerial que deixou de oferecer o acordo.",
                "is_correta": False,
            },
            {
                "letra": "C",
                "texto": "Requerer a remessa dos autos ao órgão superior de revisão do Ministério Público, na forma do art. 28 do Código de Processo Penal.",
                "is_correta": True,
            },
            {
                "letra": "D",
                "texto": "Aguardar a sentença condenatória, momento em que o ANPP deverá ser obrigatoriamente convertido em suspensão condicional da pena.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Código de Processo Penal", "autores": "Art. 28-A, caput e § 14"},
        ],
    },
    {
        "vinheta": "Direito do Trabalho — Rescisão por acordo mútuo (distrato trabalhista)",
        "enunciado": (
            "Juliana, empregada contratada por prazo indeterminado há quatro anos pela sociedade empresária Alfa Ltda., manifestou interesse "
            "em encerrar o vínculo para mudar-se de cidade, e o empregador concordou em extinguir o contrato por mútuo acordo (art. 484-A da CLT). "
            "Sobre as verbas rescisórias e efeitos legais dessa modalidade de extinção contratual, assinale a afirmativa correta."
        ),
        "area": AreaConhecimento.DIREITO_TRABALHO,
        "nivel": NivelDificuldade.MEDIO,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "Nos termos do art. 484-A da CLT, na extinção por acordo entre empregado e empregador serão devidas por metade o aviso prévio, "
            "se indenizado, e a indenização sobre o saldo do FGTS (20%), e na integralidade as demais verbas trabalhistas. Permite-se a movimentação "
            "de até 80% do saldo da conta vinculada do FGTS, mas não há autorização de ingresso no Programa de Seguro-Desemprego (§ 2º)."
        ),
        "topicos": ["Estabilidades, Extinção Contratual, Prescrição e Direito Coletivo do Trabalho"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "Juliana receberá por metade o aviso prévio, se indenizado, e a indenização sobre o saldo do FGTS, podendo sacar até 80% dos depósitos do FGTS, sem direito ao seguro-desemprego.",
                "is_correta": True,
            },
            {
                "letra": "B",
                "texto": "Juliana receberá metade do 13º salário proporcional, das férias proporcionais e do aviso prévio indenizado, além de habilitar-se ao seguro-desemprego por metade das parcelas.",
                "is_correta": False,
            },
            {
                "letra": "C",
                "texto": "Juliana poderá movimentar 100% da conta vinculada do FGTS, mas não terá direito a nenhuma indenização sobre o saldo fundiário.",
                "is_correta": False,
            },
            {
                "letra": "D",
                "texto": "O acordo somente terá validade jurídica se for previamente homologado pelo sindicato da categoria profissional ou perante a Vara do Trabalho.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Consolidação das Leis do Trabalho (CLT)", "autores": "Art. 484-A"},
        ],
    },
    {
        "vinheta": "Direito Tributário — Denúncia espontânea da infração",
        "enunciado": (
            "A sociedade empresária Horizonte Comércio Ltda. constatou, antes de qualquer procedimento administrativo ou medida de fiscalização "
            "por parte da Fazenda Estadual, que deixara de declarar e recolher determinado valor de imposto estadual vencido há dois meses. "
            "Para regularizar imediatamente sua situação e afastar a incidência de multa nos termos do art. 138 do Código Tributário Nacional, "
            "a contribuinte consulta seu advogado. Considerando o CTN e a jurisprudência sumulada do STJ, assinale a orientação correta."
        ),
        "area": AreaConhecimento.DIREITO_TRIBUTARIO,
        "nivel": NivelDificuldade.DIFICIL,
        "fonte": "Modelo FGV — 48º Exame OAB",
        "ano": 2026,
        "comentario": (
            "Nos termos do art. 138 do CTN e da Súmula 360 do STJ, a responsabilidade por infrações é excluída pela denúncia espontânea "
            "acompanhada do pagamento integral do tributo devido e dos juros de mora (afastando tanto a multa punitiva quanto a moratória). "
            "Contudo, segundo o art. 155-A, § 1º, do CTN e a jurisprudência pacífica do STJ, o simples parcelamento não configura pagamento integral "
            "nem caracteriza denúncia espontânea."
        ),
        "topicos": ["Obrigação Tributária, Sujeição Passiva, Responsabilidade e Denúncia Espontânea"],
        "alternativas": [
            {
                "letra": "A",
                "texto": "A denúncia espontânea acompanhada de pedido de parcelamento do débito exclui imediatamente a multa moratória e os juros de mora.",
                "is_correta": False,
            },
            {
                "letra": "B",
                "texto": "Para configurar a denúncia espontânea e excluir a cobrança de multa, a confissão antes de qualquer medida fiscalizatória deve ser acompanhada do pagamento integral do tributo devido e dos juros de mora.",
                "is_correta": True,
            },
            {
                "letra": "C",
                "texto": "A denúncia espontânea exclui apenas a multa punitiva de ofício, permanecendo sempre exigível a multa moratória pelo atraso.",
                "is_correta": False,
            },
            {
                "letra": "D",
                "texto": "Ainda que o tributo já tivesse sido declarado em GIA/DCTF pela empresa e apenas não pago no vencimento, o pagamento integral posterior configuraria denúncia espontânea.",
                "is_correta": False,
            },
        ],
        "referencias": [
            {"titulo": "Código Tributário Nacional e Jurisprudência do STJ", "autores": "Art. 138 do CTN e Súmula 360 do STJ"},
        ],
    },
]


def preparar_schema_mysql():
    """
    Ajusta colunas legadas (ENUM médico -> VARCHAR compatível com SQLAlchemy + Sequelize)
    e garante a coluna `area` na tabela `topicos`.
    """
    dialect = engine.dialect.name
    if dialect != "mysql":
        return

    with engine.begin() as conn:
        tables = {r[0] for r in conn.execute(text("SHOW TABLES")).fetchall()}
        if "questoes" in tables:
            conn.execute(text("ALTER TABLE questoes MODIFY COLUMN area VARCHAR(100) NOT NULL"))
            conn.execute(text("ALTER TABLE questoes MODIFY COLUMN nivel VARCHAR(20) NOT NULL"))
        if "topicos" in tables:
            cols = {r[0] for r in conn.execute(text("SHOW COLUMNS FROM topicos")).fetchall()}
            if "area" not in cols:
                conn.execute(text("ALTER TABLE topicos ADD COLUMN area VARCHAR(100) NULL AFTER nome"))


def limpar_banco():
    """Remove todas as questões, alternativas, referências e tópicos anteriores."""
    db = SessionLocal()
    try:
        print("🧹 Limpando registros anteriores do banco de dados...")
        db.execute(text("DELETE FROM questao_topico"))
        db.execute(text("DELETE FROM alternativas"))
        db.execute(text("DELETE FROM referencias"))
        db.execute(text("DELETE FROM questoes"))
        db.execute(text("DELETE FROM topicos"))
        db.commit()
        print("   Banco limpo com sucesso!")
    except Exception as e:
        db.rollback()
        print(f"   Erro ao limpar banco: {e}")
        raise
    finally:
        db.close()


def seed(reset: bool = False):
    init_db()
    preparar_schema_mysql()
    if reset:
        limpar_banco()

    db = SessionLocal()
    try:
        print(f"🌱 Inserindo tópicos do {EDITAL_INFO['exame']} ({EDITAL_INFO['banca_nome']})...")
        topico_map = {}
        for t_data in TOPICOS_EDITAL_OAB:
            existing = db.query(Topico).filter_by(nome=t_data["nome"]).first()
            if not existing:
                topico = Topico(
                    nome=t_data["nome"],
                    area=t_data["area"],
                    descricao=t_data["descricao"],
                )
                db.add(topico)
                db.flush()
                topico_map[t_data["nome"]] = topico
                print(f"   + [{t_data['area']}] {t_data['nome']}")
            else:
                if not existing.area and t_data.get("area"):
                    existing.area = t_data["area"]
                if not existing.descricao and t_data.get("descricao"):
                    existing.descricao = t_data["descricao"]
                topico_map[t_data["nome"]] = existing
                print(f"   ⏭ [{t_data['area']}] {t_data['nome']} (já existe)")

        print("\n🌱 Inserindo questões exemplo no padrão FGV/OAB (4 alternativas A-D)...")
        for q_raw in QUESTOES_EXEMPLO:
            q_data = dict(q_raw)
            existing = db.query(Questao).filter_by(enunciado=q_data["enunciado"]).first()
            if existing:
                print(f"   ⏭ Questão já existe (id={existing.id})")
                continue

            topico_nomes = q_data.pop("topicos")
            alternativas_data = q_data.pop("alternativas")
            referencias_data = q_data.pop("referencias")

            questao = Questao(**q_data)

            for t_nome in topico_nomes:
                if t_nome in topico_map:
                    questao.topicos.append(topico_map[t_nome])

            for alt in alternativas_data:
                questao.alternativas.append(Alternativa(**alt))

            for ref in referencias_data:
                questao.referencias.append(Referencia(**ref))

            db.add(questao)
            db.flush()
            print(f"   + Q{questao.id} [{questao.area.value}]: {questao.enunciado[:65]}...")

        db.commit()
        print("\n✅ Seeds OAB/FGV concluídos com sucesso!")
    except Exception as e:
        db.rollback()
        print(f"❌ Erro ao executar seeds: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seeds do 48º Exame OAB / FGV")
    parser.add_argument("--reset", action="store_true", help="Limpa dados antigos antes de inserir os tópicos e questões da OAB")
    args = parser.parse_args()
    seed(reset=args.reset)
