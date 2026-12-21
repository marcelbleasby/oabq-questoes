"""
Dados oficiais e conteúdo programático do 48º Exame de Ordem Unificado (OAB / Banca FGV).
Edital de Abertura publicado em 21/09/2026:
https://s.oab.org.br/arquivos/2026/09/fb43fb37-838e-4d33-a863-99fa1f98b921.pdf
"""

EDITAL_INFO = {
    "exame": "48º Exame de Ordem Unificado",
    "banca": "FGV",
    "banca_nome": "Fundação Getulio Vargas (FGV)",
    "data_publicacao": "2026-09-21",
    "data_prova_objetiva": "2027-01-10",
    "total_questoes_objetiva": 80,
    "alternativas_por_questao": 4,  # A, B, C e D (item 3.4.1.4 do Edital)
    "pontuacao_aprovacao": 40,      # Mínimo 50% (item 4.1.3 do Edital)
    "url_edital": "https://s.oab.org.br/arquivos/2026/09/fb43fb37-838e-4d33-a863-99fa1f98b921.pdf",
}

# Ordem e faixas exatas das 80 questões no Caderno Tipo 1 (Branca) da FGV (validado no 47º EOU)
FAIXAS_CADERNO_1_FASE = [
    (1, 8, "Ética e Estatuto da OAB"),
    (9, 10, "Filosofia do Direito"),
    (11, 16, "Direito Constitucional"),
    (17, 18, "Direitos Humanos"),
    (19, 20, "Direito Eleitoral"),
    (21, 22, "Direito Internacional"),
    (23, 24, "Direito Financeiro"),
    (25, 29, "Direito Tributário"),
    (30, 34, "Direito Administrativo"),
    (35, 36, "Direito Ambiental"),
    (37, 42, "Direito Civil"),
    (43, 44, "Direito da Criança e do Adolescente"),
    (45, 46, "Direito do Consumidor"),
    (47, 50, "Direito Empresarial"),
    (51, 56, "Direito Processual Civil"),
    (57, 62, "Direito Penal"),
    (63, 68, "Direito Processual Penal"),
    (69, 70, "Direito Previdenciário"),
    (71, 75, "Direito do Trabalho"),
    (76, 80, "Direito Processual do Trabalho"),
]

# Distribuição oficial das 80 questões da 1ª Fase FGV/OAB
# (Respeitando o mínimo de 15% para Ética/EAOAB, Direitos Humanos e Filosofia do Direito — item 3.4.1.1)
DISTRIBUICAO_1_FASE = {area: (fim - ini + 1) for ini, fim, area in FAIXAS_CADERNO_1_FASE}

# Exemplos reais extraídos da prova aplicada do 47º Exame de Ordem Unificado (FGV — Tipo 1 Branca)
# utilizados exclusivamente como referência estilística (few-shot) de cadência, parágrafos e distratores.
EXEMPLOS_ESTILO_FGV_47_EXAME = {
    "Ética e Estatuto da OAB": {
        "enunciado": (
            "O advogado Fabrício foi contratado pelo Banco Alfa, por meio de sua sociedade individual de advocacia, "
            "para representá-lo em todas as ações de responsabilidade civil, no Estado Beta.\n\n"
            "No exercício da representação, Fabrício, por estar viajando a lazer, perdeu o prazo de contestação em "
            "25 ações ajuizadas contra o banco. Como consequência, foi decretada a revelia e, com a presunção de "
            "veracidade dos fatos alegados nas petições iniciais, o Banco Alfa foi condenado a pagar um alto montante "
            "em indenizações, sem que fosse analisada a sua culpa.\n\n"
            "Sobre a responsabilidade pessoal de Fabrício pelos danos causados ao banco, com base no disposto no "
            "Estatuto da Advocacia e da OAB, assinale a afirmativa correta."
        ),
        "alternativas": [
            "(A) Fabrício responde de forma subsidiária e ilimitada pelos danos causados ao Banco Alfa, sem prejuízo da responsabilidade disciplinar que pode ser apurada em virtude de sua omissão.",
            "(B) Fabrício responde de forma solidária com a sociedade individual de advocacia pelos danos causados ao Banco Alfa, uma vez que sua responsabilidade é compartilhada com a sociedade.",
            "(C) Fabrício não pode ser responsabilizado pelos danos causados ao Banco Alfa, pois a sua sociedade individual de advocacia limita a sua responsabilidade pessoal pelas ações no exercício da advocacia.",
            "(D) A responsabilidade de Fabrício pelos danos causados ao Banco Alfa é limitada, devendo ser assumida apenas pela sociedade individual de advocacia, uma vez que a sociedade detém a personalidade jurídica.",
        ],
    },
    "Filosofia do Direito": {
        "enunciado": (
            "Leia o trecho a seguir.\n\n"
            "“A vontade geral é mais que simplesmente a vontade de todos (somatória dos interesses particulares), pois "
            "aquela visa à realização do interesse comum e público, e esta visa aos interesses particulares. Mais que isso, "
            "deve-se esclarecer que a vontade geral não está lastreada na ideia de unanimidade; ela não é geral por ser "
            "unânime, por não haver discordância, mas porque nela estarão contadas todas as ideias, todas as contribuições.”\n"
            "(ROUSSEAU, Jean-Jacques. O Contrato Social. Rio de Janeiro: Nova Fronteira, 2011)\n\n"
            "Com base na Filosofia do Direito de Jean-Jacques Rousseau, assinale a afirmativa correta."
        ),
        "alternativas": [
            "(A) A vontade geral, embora distinta da soma das vontades individuais, pode legitimar leis de conteúdo particularizado, desde que estas promovam utilidade social imediata.",
            "(B) A vontade geral, enquanto expressão do consenso majoritário, legitima a prevalência de interesses predominantes na sociedade, ainda que estes não correspondam ao bem comum.",
            "(C) A vontade geral, por visar ao interesse comum, impõe a generalidade e a abstração das leis, sendo incompatível com a produção normativa voltada aos destinatários determinados ou interesses setoriais.",
            "(D) A vontade geral coincide com a vontade da maioria, desde que formalmente expressa por meio do procedimento legislativo, sendo irrelevante a distinção entre interesse comum e interesses particulares.",
        ],
    },
    "Direito Constitucional": {
        "enunciado": (
            "O Estado Alfa apresentou um aumento significativo no número de processos judiciais em determinada comarca, "
            "o que gerou uma sobrecarga de serviço na única Vara Judiciária existente, com reflexos negativos para os advogados que ali atuavam.\n\n"
            "Diante dessa situação, o Governador do Estado encaminhou à Assembleia Legislativa um projeto de lei propondo a criação "
            "de três novas Varas Judiciárias na referida comarca, sob o argumento de que a ampliação da estrutura do Poder Judiciário "
            "é essencial para garantir o acesso à Justiça. O projeto foi aprovado pela Assembleia Legislativa e sancionado pelo Governador, tornando-se lei estadual.\n\n"
            "Um legitimado à deflagração do controle concentrado de constitucionalidade consultou você, como advogado(a), a respeito "
            "da conformidade constitucional desse diploma normativo.\n\n"
            "Em relação à referida lei estadual, assinale a opção que expressa a resposta correta a ser dada."
        ),
        "alternativas": [
            "(A) Atende aos pressupostos constitucionais, pois o aumento da demanda processual justifica a criação de novas Varas Judiciárias, medida que pode ser proposta pelo chefe do Poder Executivo Estadual.",
            "(B) É válida, desde que o Tribunal de Justiça do Estado Alfa tenha manifestado concordância prévia com o projeto de lei, conditio sine qua non para o seguimento do processo legislativo no âmbito da Assembleia Legislativa de Alfa.",
            "(C) Não observa a disciplina constitucional aplicável ao tema, pois a iniciativa para a criação das novas Varas Judiciárias, nas circunstâncias apresentadas, compete privativamente ao Tribunal de Justiça do Estado Alfa, não ao Governador.",
            "(D) É dissonante do sistema constitucional brasileiro, pois a criação de novas Varas Judiciárias deve ser promovida por iniciativa de parlamentares ou do próprio Poder Judiciário, cabendo ao Poder Legislativo a análise da respectiva proposição.",
        ],
    },
    "Direito Administrativo": {
        "enunciado": (
            "Após o regular processo licitatório, o Estado Alfa e a sociedade empresária Beta celebraram contrato administrativo "
            "visando à prestação de determinado serviço público à coletividade em geral.\n\n"
            "No curso da avença, contudo, o poder público aventou a possibilidade de, mediante decreto do Chefe do Poder Executivo e "
            "por motivo de interesse público, retomar o serviço, por meio do instituto da encampação.\n\n"
            "Irresignado, o diretor executivo da entidade privada procurou você para, na qualidade de advogado(a), prestar-lhe a devida consultoria jurídica.\n\n"
            "Nesse cenário, considerando as disposições da Lei nº 8.987/1995, que dispõe sobre o regime de concessão e permissão da prestação "
            "de serviços públicos, assinale a opção que apresenta, corretamente, a orientação jurídica prestada."
        ),
        "alternativas": [
            "(A) A retomada do serviço público por parte do Estado Alfa, com base no instituto da encampação, dispensa prévio pagamento de indenização à sociedade empresária Beta.",
            "(B) O interesse público na retomada do serviço por parte do Estado Alfa legitima a caducidade do contrato administrativo, não sendo caso de aplicabilidade do instituto da encampação.",
            "(C) Inexistindo inadimplemento contratual imputado à sociedade empresária Beta, é vedado ao poder público retomar o serviço durante o prazo da concessão, ainda que se alegue a existência de motivo de interesse público.",
            "(D) Para que o Estado Alfa possa, legitimamente, invocar o instituto da encampação, é necessário que esteja presente motivo de interesse público, sem o prejuízo da edição de lei autorizativa específica e de prévio pagamento de indenização à sociedade empresária Beta.",
        ],
    },
    "Direito Tributário": {
        "enunciado": (
            "A sociedade empresária Equipamentos Ltda. precisa participar de uma licitação pública e, para isso, deve apresentar certidão de regularidade fiscal municipal.\n\n"
            "Ao solicitar o documento na Prefeitura, o contador da sociedade empresária foi comunicado que existe um débito de IPTU do exercício de 2026 "
            "ainda não vencido (vencimento em 30 dias) e outro débito de taxa municipal, que está com a exigibilidade suspensa por força de liminar em mandado de segurança.\n\n"
            "O servidor público da Prefeitura informou que, por existirem débitos tributários em aberto, só pode emitir uma certidão positiva, "
            "o que impedirá a sociedade empresária de participar da licitação.\n\n"
            "Diante desse cenário, assinale a afirmativa correta."
        ),
        "alternativas": [
            "(A) A certidão negativa a ser emitida deverá conter apenas os débitos não vencidos, excluindo-se os débitos com exigibilidade suspensa, que devem constar como positivos.",
            "(B) A Prefeitura está correta ao emitir uma certidão positiva, pois se exige a efetiva quitação de todos os tributos para a expedição de certidão negativa ou positiva com efeitos de negativa.",
            "(C) A sociedade empresária poderá obter certidão negativa apenas em relação ao débito com exigibilidade suspensa, mas o débito de IPTU não vencido impede a emissão de certidão negativa.",
            "(D) A sociedade empresária não faz jus a uma certidão negativa, pois existem débitos tributários relacionados a ela, mas poderá obter uma certidão positiva com efeitos de negativa.",
        ],
    },
    "Direito Civil": {
        "enunciado": (
            "Carla, atriz iniciante, participou de uma campanha publicitária para determinada marca de roupas, autorizando expressamente "
            "o uso de sua imagem em redes sociais da contratante por seis meses.\n\n"
            "Encerrado o prazo contratual, a imagem de Carla continuou sendo utilizada em novas campanhas publicitárias, inclusive vinculando "
            "sua fotografia a produtos que não existiam à época da autorização inicial.\n\n"
            "Ao tomar conhecimento, Carla procurou assessoria jurídica especializada para orientá-la sobre a possibilidade de exigir a cessação "
            "da utilização de sua imagem, bem como a reparação pelos danos suportados.\n\n"
            "Assinale a opção que apresenta, à luz do Código Civil e da jurisprudência consolidada do Superior Tribunal de Justiça, a orientação jurídica correta."
        ),
        "alternativas": [
            "(A) A utilização da imagem de Carla após o prazo inicialmente autorizado é lícita, pois a autorização para uso de imagem possui natureza irretratável.",
            "(B) A utilização da imagem após o prazo contratual apenas gera responsabilidade civil se Carla comprovar prejuízo econômico direto decorrente da divulgação.",
            "(C) A utilização da imagem após o prazo autorizado não configura ilícito, pois a empresa possui direito de exploração econômica da campanha publicitária produzida.",
            "(D) A utilização da imagem de Carla após o término da autorização constitui violação a direito da personalidade, sendo cabível a cessação da divulgação e eventual indenização por danos.",
        ],
    },
    "Direito Processual Civil": {
        "enunciado": (
            "Juliana moveu ação indenizatória contra Antônio, na qual requereu a condenação dele, no montante de R$ 10.000,00. "
            "Na sua petição inicial, Juliana requereu gratuidade de justiça, que, ato contínuo, foi concedida de forma integral.\n\n"
            "Após o fim da fase instrutória, o Magistrado proferiu sentença julgando procedentes os pedidos de Juliana, embora tenha fixado "
            "honorários de sucumbência abaixo dos esperados por Paula, advogada que representa Juliana na ação.\n\n"
            "Inconformada com a decisão, Paula, que possui recursos suficientes para pagar custas e despesas processuais, pretende recorrer "
            "exclusivamente quanto aos honorários de sucumbência fixados em seu favor.\n\n"
            "Sobre a pretensão de Paula, assinale a afirmativa correta."
        ),
        "alternativas": [
            "(A) Não é cabível recurso para a reforma de sentença no que tange aos honorários de sucumbência, devendo Paula ajuizar ação própria para requerer a majoração dos honorários fixados.",
            "(B) É admitida a interposição de recurso para a majoração de honorários de sucumbência, e Paula não precisará arcar com o preparo, uma vez que Juliana é beneficiária da gratuidade de justiça.",
            "(C) É admitida a interposição de recurso para a majoração de honorários de sucumbência, embora Paula tenha que arcar com o preparo do recurso e dividir o valor das custas processuais pagas pelas partes ao longo do processo.",
            "(D) É admitida a interposição de recurso para a majoração de honorários de sucumbência e Paula terá de arcar com o preparo do recurso, tendo em vista que possui recursos suficientes para pagá-lo e não faz jus à gratuidade de justiça.",
        ],
    },
    "Direito Penal": {
        "enunciado": (
            "José planejou subtrair um valioso equipamento de informática de uma loja no período noturno. Para tanto, convenceu Pierre, "
            "primário e de bons antecedentes, a executar a ação. Pierre confiou no planejamento de José, pois tinha ciência de que este era "
            "reincidente específico em crimes patrimoniais. O plano consistia em Pierre arrombar a porta lateral da loja com um pé de cabra, "
            "subtrair o objeto e se encontrar com José a duas quadras de distância, onde este o aguardaria em um carro ligado para garantir a fuga.\n\n"
            "Pierre seguiu o plano à risca: arrombou a porta, pegou o equipamento e foi ao encontro de José. Ambos dividiram o produto do crime, "
            "mas foram descobertos e presos. A perícia técnica comprovou o rompimento de obstáculo à subtração. Ao final, José e Pierre foram "
            "denunciados pela prática do crime de furto qualificado pelo rompimento de obstáculo (Art. 155, § 4º, inciso I, do Código Penal).\n\n"
            "Diante de tal situação hipotética, assinale a afirmativa correta."
        ),
        "alternativas": [
            "(A) Pierre é autor e José é partícipe do crime de furto, sendo a reincidência uma circunstância pessoal incomunicável a Pierre.",
            "(B) José deve responder por furto simples, pois o rompimento de obstáculo foi executado pessoalmente por outrem, e não se comunica com ele.",
            "(C) Ambos respondem como coautores do furto qualificado, sendo a reincidência comunicável a Pierre, pois estava ciente dessa circunstância que agrava a pena.",
            "(D) José e Pierre devem responder como coautores do furto qualificado pelo rompimento de obstáculo, sendo a reincidência uma circunstância pessoal incomunicável a Pierre.",
        ],
    },
    "Direito do Trabalho": {
        "enunciado": (
            "Mariana, empregada gestante, foi dispensada sem justa causa por seu empregador, uma pequena sociedade empresária de consultoria, "
            "quando, sem saber, estava no terceiro mês de gravidez.\n\n"
            "Após a dispensa, ela procurou saber sobre os seus direitos e descobriu que estava grávida no momento da rescisão. Imediatamente, "
            "comunicou o fato ao empregador, que se recusou a reintegrá-la, alegando desconhecimento da gravidez no momento da dispensa e que "
            "a gravidez só foi confirmada após o término do contrato.\n\n"
            "Em razão disso, Mariana buscou a sua orientação jurídica para saber se tem direito à estabilidade provisória da gestante e se o "
            "desconhecimento do empregador, a respeito de sua condição, afasta esse direito.\n\n"
            "Sobre a hipótese, assinale a opção que apresenta a correta orientação jurídica a ser dada."
        ),
        "alternativas": [
            "(A) Mariana tem direito à estabilidade da gestante, mas não à reintegração; a garantia restringe-se aos salários e demais direitos correspondentes ao período de estabilidade.",
            "(B) Mariana tem direito à estabilidade provisória da gestante desde a confirmação da gravidez, e tem direito à reintegração ou à indenização substitutiva correspondente ao período.",
            "(C) Mariana tem direito à estabilidade da gestante, mas o empregador só seria obrigado a reintegrá-la se a gravidez tivesse sido comunicada por meio de atestado médico antes da dispensa.",
            "(D) Mariana não tem direito à estabilidade da gestante, pois o empregador desconhecia a condição dela no momento da dispensa, e a lei exige a comunicação formal da gravidez antes da rescisão.",
        ],
    },
}

# Conteúdo programático estruturado por disciplina e tópico com base no Edital do 48º EOU
# (Granularidade expandida para matérias extensas — 88 tópicos distribuídos nas 20 disciplinas)
TOPICOS_EDITAL_OAB = [
    # 1. Ética e Estatuto da OAB (4 tópicos — 60 questões)
    {
        "nome": "Atividade de Advocacia, Direitos e Prerrogativas",
        "area": "Ética e Estatuto da OAB",
        "descricao": "Atos privativos de advogado, mandato judicial, inviolabilidade do escritório e comunicações, desagravo público e prerrogativas profissionais (Lei 8.906/1994 e Regulamento Geral).",
    },
    {
        "nome": "Inscrição, Sociedade de Advogados e Advogado Empregado",
        "area": "Ética e Estatuto da OAB",
        "descricao": "Requisitos de inscrição, estágio profissional, sociedade pluriprofissional e unipessoal de advocacia, responsabilidade dos sócios, jornada, salário e honorários de sucumbência do advogado empregado.",
    },
    {
        "nome": "Incompatibilidades, Impedimentos e Honorários Advocatícios",
        "area": "Ética e Estatuto da OAB",
        "descricao": "Hipóteses de incompatibilidade total e impedimento parcial (arts. 27 a 30 do EAOAB), honorários convencionados, arbitrados, de sucumbência e assistenciais, prescrição e cobrança.",
    },
    {
        "nome": "Infrações, Sanções Disciplinares, Processo na OAB e Publicidade",
        "area": "Ética e Estatuto da OAB",
        "descricao": "Publicidade profissional (Código de Ética e Disciplina e Provimento 205/2021), censura, suspensão, exclusão e multa, processo disciplinar, órgãos da OAB (Conselho Federal, Seccionais, Subseções e CAA) e eleições.",
    },

    # 2. Filosofia do Direito (2 tópicos — 30 questões)
    {
        "nome": "Jusnaturalismo, Positivismo Jurídico e Pós-Positivismo",
        "area": "Filosofia do Direito",
        "descricao": "Pensamento clássico (Aristóteles, Tomás de Aquino), contratualistas (Hobbes, Locke, Rousseau, Kant), positivismo normativista (Kelsen, Hart) e pós-positivismo / neoconstitucionalismo (Dworkin, Alexy).",
    },
    {
        "nome": "Teoria da Norma, Hermenêutica Jurídica e Justiça",
        "area": "Filosofia do Direito",
        "descricao": "Teoria da justiça (John Rawls, utilitarismo), validade, vigência e eficácia, interpretação e argumentação jurídica, equidade e solução de antinomias e lacunas (Bobbio, Miguel Reale).",
    },

    # 3. Direito Constitucional — Anexo II (7 tópicos — 105 questões)
    {
        "nome": "Teoria da Constituição, Poder Constituinte e Eficácia das Normas",
        "area": "Direito Constitucional",
        "descricao": "Conceito e classificação das constituições, aplicabilidade e eficácia das normas constitucionais, poder constituinte originário, derivado reformador e decorrente, mutação e hermenêutica constitucional.",
    },
    {
        "nome": "Direitos Individuais, Coletivos, Sociais e Remédios Constitucionais",
        "area": "Direito Constitucional",
        "descricao": "Direitos e deveres individuais e coletivos (art. 5º da CF), direitos sociais (arts. 6º a 11). Habeas Corpus, Habeas Data (Lei 9.507/97), Mandado de Segurança Individual e Coletivo (Lei 12.016/09), Mandado de Injunção (Lei 13.300/16) e Ação Popular (Lei 4.717/65).",
    },
    {
        "nome": "Nacionalidade, Direitos Políticos e Partidos Políticos na Constituição",
        "area": "Direito Constitucional",
        "descricao": "Brasileiros natos e naturalizados, cargos privativos, perda e reaquisição da nacionalidade (EC 131/2023), soberania popular, plebiscito, referendo, iniciativa popular, elegibilidade, inelegibilidades constitucionais e autonomia partidária (arts. 12 a 17 da CF).",
    },
    {
        "nome": "Organização do Estado, Repartição de Competências e Intervenção",
        "area": "Direito Constitucional",
        "descricao": "União, Estados, Distrito Federal, Municípios e Territórios, bens públicos constitucionais, repartição de competências privativas, exclusivas, comuns e concorrentes, intervenção federal e estadual, Administração Pública constitucional (arts. 37 a 41).",
    },
    {
        "nome": "Poder Legislativo, CPIs, Fiscalização Contábil e Processo Legislativo",
        "area": "Direito Constitucional",
        "descricao": "Congresso Nacional, Câmara e Senado, estatuto dos congressistas e imunidades parlamentares, Comissões Parlamentares de Inquérito (CPIs), Tribunal de Contas da União, processo legislativo ordinário, sumário, emendas constitucionais, leis complementares, leis delegadas e medidas provisórias.",
    },
    {
        "nome": "Poder Executivo, Poder Judiciário, Funções Essenciais e Ordem Social",
        "area": "Direito Constitucional",
        "descricao": "Atribuições e responsabilidade do Presidente da República, Conselho da República e Defesa (Estado de Defesa e Sítio), estrutura e competências do Poder Judiciário (STF, CNJ, STJ), Ministério Público, Advocacia Pública, Defensoria Pública, Ordem Econômica e Ordem Social.",
    },
    {
        "nome": "Controle de Constitucionalidade e Súmula Vinculante",
        "area": "Direito Constitucional",
        "descricao": "Controle preventivo e repressivo, difuso e concentrado, ADI, ADC, ADO (Lei 9.868/99), ADPF (Lei 9.882/99), modulação de efeitos, Súmula Vinculante e Reclamação Constitucional (Lei 11.417/06), representação de inconstitucionalidade estadual.",
    },

    # 4. Direitos Humanos (2 tópicos — 30 questões)
    {
        "nome": "Sistema Global e Sistema Interamericano de Direitos Humanos",
        "area": "Direitos Humanos",
        "descricao": "Declaração Universal, Pactos Internacionais de 1966 (PIDCP e PIDESC), protocolos facultativos, Convenção Americana sobre Direitos Humanos (Pacto de São José da Costa Rica), Comissão e Corte Interamericana de Direitos Humanos.",
    },
    {
        "nome": "Incorporação de Tratados e Proteção de Grupos Vulneráveis",
        "area": "Direitos Humanos",
        "descricao": "Hierarquia dos tratados de direitos humanos no Brasil (art. 5º, § 3º, CF e status supralegal), controle de convencionalidade, Incidente de Deslocamento de Competência (IDC), Convenção sobre Pessoas com Deficiência, igualdade racial, povos indígenas e refugiados.",
    },

    # 5. Direito Eleitoral (3 tópicos — 45 questões)
    {
        "nome": "Direitos Políticos, Elegibilidade e Inelegibilidades (Lei da Ficha Limpa)",
        "area": "Direito Eleitoral",
        "descricao": "Alistamento e voto, condições de elegibilidade, desincompatibilização, inelegibilidades constitucionais (art. 14 da CF) e infraconstitucionais da LC 64/1990 (Lei da Ficha Limpa).",
    },
    {
        "nome": "Partidos Políticos, Federações, Registro e Financiamento de Campanha",
        "area": "Direito Eleitoral",
        "descricao": "Criação, fusão, incorporação, cláusula de desempenho, fidelidade partidária e federações partidárias (Lei 9.096/1995), convenções, cotas de gênero, registro de candidatura, arrecadação, gastos e prestação de contas eleitorais (Lei 9.504/1997).",
    },
    {
        "nome": "Propaganda Eleitoral, Ações Eleitorais e Justiça Eleitoral",
        "area": "Direito Eleitoral",
        "descricao": "Propaganda eleitoral antecipada, na internet, rádio/TV e direito de resposta, pesquisas eleitorais, organização da Justiça Eleitoral, AIRC, AIJE, AIME, Representações por captação ilícita de sufrágio/condutas vedadas, RCED e crimes eleitorais.",
    },

    # 6. Direito Internacional (2 tópicos — 30 questões)
    {
        "nome": "Direito Internacional Público, Tratados e Condição Jurídica do Estrangeiro",
        "area": "Direito Internacional",
        "descricao": "Fontes e tratados internacionais (Convenção de Viena de 1969), imunidade de jurisdição e execução de Estados e organizações, Direito do Mar, nacionalidade e Lei de Migração (Lei 13.445/2017): deportação, expulsão, repatriação e extradição.",
    },
    {
        "nome": "Direito Internacional Privado, Homologação de Sentença e Cooperação",
        "area": "Direito Internacional",
        "descricao": "Elementos de conexão na LINDB (arts. 7º a 17), prova e aplicação da lei estrangeira, ordem pública, competência internacional concorrente e exclusiva (arts. 21 a 25 do CPC), carta rogatória, auxílio direto e homologação de decisão estrangeira no STJ.",
    },

    # 7. Direito Financeiro (2 tópicos — 30 questões)
    {
        "nome": "Orçamento Público: PPA, LDO, LOA e Princípios Orçamentários",
        "area": "Direito Financeiro",
        "descricao": "Leis orçamentárias na CF/88 (arts. 165 a 169), ciclo e princípios orçamentários, orçamento impositivo e emendas parlamentares, créditos adicionais (suplementares, especiais e extraordinários) e vedações constitucionais (Lei 4.320/1964).",
    },
    {
        "nome": "Responsabilidade Fiscal, Receita, Despesa Pública e Precatórios",
        "area": "Direito Financeiro",
        "descricao": "Lei de Responsabilidade Fiscal (LC 101/2000): limites de despesa com pessoal, geração de despesa, renúncia de receita, dívida pública, operações de crédito e restos a pagar; estágios da receita e despesa e regime constitucional de precatórios e RPV (art. 100 da CF).",
    },

    # 8. Direito Tributário — Anexo II (5 tópicos — 75 questões)
    {
        "nome": "Sistema Tributário Nacional, Espécies Tributárias e Competência",
        "area": "Direito Tributário",
        "descricao": "Conceito de tributo (art. 3º do CTN), teoria pentapartite (impostos, taxas, contribuições de melhoria, empréstimos compulsórios e contribuições especiais), competência tributária, bitributação, bis in idem e repartição constitucional de receitas tributárias.",
    },
    {
        "nome": "Limitações ao Poder de Tributar: Princípios Tributários e Imunidades",
        "area": "Direito Tributário",
        "descricao": "Princípios da legalidade e suas exceções, anterioridade anual e nonagesimal, irretroatividade, isonomia, capacidade contributiva, não confisco e liberdade de tráfego; imunidades recíproca, religiosa, partidária/sindical/educacional/assistencial, cultural e musical.",
    },
    {
        "nome": "Obrigação Tributária, Sujeição Passiva, Responsabilidade e Denúncia Espontânea",
        "area": "Direito Tributário",
        "descricao": "Obrigação principal e acessória, fato gerador, domicílio tributário, solidariedade, capacidade tributária passiva, substituição tributária, responsabilidade de sucessores e de terceiros/sócios (arts. 128 a 137 do CTN e Súmula 435/STJ) e denúncia espontânea (art. 138 do CTN).",
    },
    {
        "nome": "Crédito Tributário: Lançamento, Suspensão, Extinção e Exclusão",
        "area": "Direito Tributário",
        "descricao": "Constituição do crédito e modalidades de lançamento (ofício, declaração e homologação), hipóteses de suspensão da exigibilidade (art. 151 do CTN), extinção, pagamento indevido, compensação, decadência e prescrição tributária, isenção e anistia.",
    },
    {
        "nome": "Impostos em Espécie, Reforma Tributária, Dívida Ativa e Execução Fiscal",
        "area": "Direito Tributário",
        "descricao": "Impostos federais, estaduais e municipais e diretrizes constitucionais da Reforma Tributária (EC 132/2023 — IBS, CBS e Imposto Seletivo), garantias e privilégios do crédito, fraude à execução fiscal (art. 185 do CTN), certidões, Lei 6.830/80 (LEF) e ações tributárias.",
    },

    # 9. Direito Administrativo — Anexo II (6 tópicos — 90 questões)
    {
        "nome": "Princípios, LINDB e Organização Administrativa (Direta, Indireta e Estatais)",
        "area": "Direito Administrativo",
        "descricao": "Regime jurídico-administrativo, princípios expressos e implícitos, aplicação da LINDB ao Direito Público (Lei 13.655/18), desconcentração e descentralização, autarquias, fundações, empresas estatais (Lei 13.303/16), consórcios públicos e Terceiro Setor (OS, OSCIP e MROSC).",
    },
    {
        "nome": "Poderes Administrativos e Atos Administrativos",
        "area": "Direito Administrativo",
        "descricao": "Poderes vinculado, discricionário, hierárquico, disciplinar, regulamentar e poder de polícia (ciclos, delegação a estatais e prescrição — Lei 9.873/99); elementos, atributos, classificação, convalidação, anulação, decadência (Lei 9.784/99), revogação e cassação dos atos administrativos.",
    },
    {
        "nome": "Licitações e Contratos Administrativos (Lei nº 14.133/2021)",
        "area": "Direito Administrativo",
        "descricao": "Nova Lei de Licitações e Contratos (Lei 14.133/2021): âmbito de aplicação, fases, modalidades (pregão, concorrência, concurso, leilão e diálogo competitivo), contratação direta (inexigibilidade e dispensa), cláusulas exorbitantes, equilíbrio econômico-financeiro, sanções e extinção.",
    },
    {
        "nome": "Serviços Públicos, Concessões, Permissões, PPPs e Agências Reguladoras",
        "area": "Direito Administrativo",
        "descricao": "Princípios e classificação dos serviços públicos, regime de concessão e permissão (Lei 8.987/95: tarifa, intervenção, encampação e caducidade), Parcerias Público-Privadas patrocinada e administrativa (Lei 11.079/04) e regime das Agências Reguladoras.",
    },
    {
        "nome": "Agentes Públicos, Improbidade Administrativa e Controle",
        "area": "Direito Administrativo",
        "descricao": "Regime constitucional dos servidores públicos, acumulação, estabilidade, teto remuneratório, PAD (Lei 8.112/90), Improbidade Administrativa (Lei 8.429/92 com alterações da Lei 14.230/2021 e jurisprudência do STF), Lei Anticorrupção (Lei 12.846/13) e controle administrativo, legislativo e judicial.",
    },
    {
        "nome": "Responsabilidade Civil do Estado, Bens Públicos e Intervenção na Propriedade",
        "area": "Direito Administrativo",
        "descricao": "Responsabilidade civil objetiva e por omissão do Estado (art. 37, § 6º, CF), excludentes, ação regressiva e prescrição; classificação, afetação, desafetação, impenhorabilidade, imprescritibilidade e uso de bens públicos; desapropriação, requisição, servidão, ocupação temporária e tombamento.",
    },

    # 10. Direito Ambiental (3 tópicos — 45 questões)
    {
        "nome": "Competências Ambientais, Política Nacional, Licenciamento e EIA/RIMA",
        "area": "Direito Ambiental",
        "descricao": "Princípios do Direito Ambiental, art. 225 da CF/88, repartição de competências materiais e legislativas ambientais (LC 140/2011), instrumentos da PNMA (Lei 6.938/1981), etapas e tipos de licenciamento ambiental e exigibilidade de EIA/RIMA.",
    },
    {
        "nome": "Unidades de Conservação (SNUC) e Código Florestal",
        "area": "Direito Ambiental",
        "descricao": "Sistema Nacional de Unidades de Conservação — SNUC (Lei 9.985/2000): grupos de Proteção Integral e Uso Sustentável, criação, desafetação, zona de amortecimento e compensação ambiental; Código Florestal (Lei 12.651/2012): APP, Reserva Legal e CAR.",
    },
    {
        "nome": "Responsabilidade Ambiental Tríplice, Crimes Ambientais e Políticas Setoriais",
        "area": "Direito Ambiental",
        "descricao": "Responsabilidade civil ambiental objetiva (teoria do risco integral e obrigação propter rem — Súmulas 613, 618, 623 e 629 do STJ), infrações administrativas e crimes ambientais da pessoa física e jurídica (Lei 9.605/1998), recursos hídricos, resíduos sólidos e saneamento.",
    },

    # 11. Direito Civil — Anexo II (9 tópicos — 135 questões)
    {
        "nome": "Parte Geral I: Pessoas, Direitos da Personalidade, LGPD e Bens",
        "area": "Direito Civil",
        "descricao": "Pessoa natural, personalidade, capacidade civil, emancipação, comoriência, ausência, direitos da personalidade e proteção de dados pessoais (LGPD — Lei 13.709/18); pessoa jurídica, associações, fundações, desconsideração da personalidade jurídica (art. 50 do CC) e classificação dos bens.",
    },
    {
        "nome": "Parte Geral II: Negócio Jurídico, Defeitos, Invalidade, Prescrição e Decadência",
        "area": "Direito Civil",
        "descricao": "Planos de existência, validade e eficácia, representação, condição, termo e encargo, defeitos do negócio jurídico (erro, dolo, coação, estado de perigo, lesão e fraude contra credores), simulação, nulidade e anulabilidade, prescrição (impedimento, suspensão, interrupção e prazos) e decadência.",
    },
    {
        "nome": "Direito das Obrigações: Modalidades, Transmissão, Adimplemento e Mora",
        "area": "Direito Civil",
        "descricao": "Obrigações de dar, fazer, não fazer, alternativas, divisíveis/indivisíveis e solidárias; cessão de crédito e assunção de dívida; pagamento direto, consignação, sub-rogação, imputação, dação, novação, compensação e confusão; inadimplemento, mora, perdas e danos, juros, cláusula penal e arras.",
    },
    {
        "nome": "Responsabilidade Civil, Atos Ilícitos e Indenização",
        "area": "Direito Civil",
        "descricao": "Ato ilícito e abuso de direito (arts. 186 a 188 do CC), excludentes de ilicitude e de nexo causal, responsabilidade civil subjetiva e objetiva (art. 927, parágrafo único), responsabilidade por fato de outrem, da coisa e do animal, dano material, moral e estético e quantificação da indenização.",
    },
    {
        "nome": "Teoria Geral dos Contratos: Formação, Vícios Redibitórios, Evicção e Extinção",
        "area": "Direito Civil",
        "descricao": "Princípios contratuais (autonomia privada, função social, boa-fé objetiva), formação, estipulação em favor de terceiro, promessa de fato de terceiro, vícios redibitórios e ações edilícias, evicção, contrato preliminar, exceção de contrato não cumprido, resolução por onerosidade excessiva e resilição.",
    },
    {
        "nome": "Contratos em Espécie no Código Civil e Lei do Inquilinato",
        "area": "Direito Civil",
        "descricao": "Compra e venda (cláusulas especiais), troca, contrato estimatório, doação, locação de coisas e locação de imóveis urbanos (Lei 8.245/91), comodato e mútuo, prestação de serviços, empreitada, depósito, mandato, comissão, agência, corretagem, transporte, seguro e fiança.",
    },
    {
        "nome": "Posse, Propriedade, Usucapião e Direitos Reais",
        "area": "Direito Civil",
        "descricao": "Classificação, aquisição, efeitos e defesa da posse; propriedade, descoberta, modalidades de usucapião judicial e extrajudicial, direitos de vizinhança, condomínio geral, edilício, de lotes e multipropriedade; direito real de laje, superfície, servidões, usufruto, promessa de compra e venda, penhor, hipoteca e alienação fiduciária.",
    },
    {
        "nome": "Direito de Família: Casamento, União Estável, Parentesco, Alimentos e Curatela",
        "area": "Direito Civil",
        "descricao": "Casamento (impedimentos, invalidade, eficácia e dissolução/divórcio), união estável, pacto antenupcial e regimes de bens, bem de família, filiação, reconhecimento de filhos e multiparentalidade, poder familiar, alimentos e execução, tutela, curatela e tomada de decisão apoiada.",
    },
    {
        "nome": "Direito das Sucessões: Sucessão Legítima, Testamentária, Inventário e Partilha",
        "area": "Direito Civil",
        "descricao": "Abertura da sucessão, herança e administração, aceitação e renúncia, cessão de direitos hereditários, excluídos por indignidade e deserdação, ordem da vocação hereditária, concorrência do cônjuge e companheiro (STF), direito de representação, testamentos, codicilo, legados, sonegados, colação, inventário e partilha.",
    },

    # 12. Direito da Criança e do Adolescente — ECA (3 tópicos — 45 questões)
    {
        "nome": "Direitos Fundamentais, Prevenção, Autorização de Viagem e Conselho Tutelar",
        "area": "Direito da Criança e do Adolescente",
        "descricao": "Doutrina da proteção integral e prioridade absoluta (Lei 8.069/1990), direito à vida, saúde, liberdade, educação e profissionalização, regras de prevenção e autorização judicial/extrajudicial para viajar (arts. 83 a 85 do ECA), medidas de proteção e atribuições do Conselho Tutelar.",
    },
    {
        "nome": "Convivência Familiar e Família Substituta: Guarda, Tutela e Adoção",
        "area": "Direito da Criança e do Adolescente",
        "descricao": "Família natural e extensa, acolhimento familiar e institucional, suspensão e destituição do poder familiar, colocação em família substituta: guarda, tutela e adoção nacional e internacional (requisitos, estágio de convivência, entrega voluntária e efeitos).",
    },
    {
        "nome": "Ato Infracional, Medidas Socioeducativas (SINASE) e Crimes do ECA",
        "area": "Direito da Criança e do Adolescente",
        "descricao": "Prática de ato infracional por criança ou adolescente, apreensão em flagrante, internação provisória, garantias processuais, remissão, medidas socioeducativas (advertência até internação), execução no SINASE (Lei 12.594/2012), infrações administrativas e crimes previstos no ECA.",
    },

    # 13. Direito do Consumidor (3 tópicos — 45 questões)
    {
        "nome": "Relação de Consumo, Consumidor Equiparado, Fornecedor e Direitos Básicos",
        "area": "Direito do Consumidor",
        "descricao": "Princípios da Política Nacional das Relações de Consumo, conceito de consumidor padrão (teoria finalista mitigada/STJ) e consumidor por equiparação (arts. 2º, parágrafo único, 17 e 29 do CDC), fornecedor, direitos básicos e inversão do ônus da prova (Lei 8.078/1990).",
    },
    {
        "nome": "Responsabilidade pelo Fato e pelo Vício, Decadência, Prescrição e Desconsideração",
        "area": "Direito do Consumidor",
        "descricao": "Responsabilidade civil objetiva pelo fato do produto e do serviço / acidente de consumo (arts. 12 a 17 do CDC), responsabilidade solidária pelo vício do produto e do serviço (arts. 18 a 25), decadência e prescrição (arts. 26 e 27) e teoria menor da desconsideração da personalidade jurídica (art. 28).",
    },
    {
        "nome": "Práticas Comerciais, Proteção Contratual, Bancos de Dados e Superendividamento",
        "area": "Direito do Consumidor",
        "descricao": "Vinculação da oferta, publicidade enganosa e abusiva, práticas abusivas e cobrança de dívidas, direito de arrependimento (art. 49), bancos de dados e cadastros de consumidores, cláusulas abusivas, contratos de adesão, prevenção e tratamento do superendividamento (Lei 14.181/2021) e defesa coletiva.",
    },

    # 14. Direito Empresarial — Anexo II (5 tópicos — 75 questões)
    {
        "nome": "Empresário, Registro, Nome, Estabelecimento Empresarial e ME/EPP",
        "area": "Direito Empresarial",
        "descricao": "Caracterização do empresário e atividades excluídas (art. 966 do CC), capacidade empresarial, empresário rural, MEI/ME/EPP (LC 123/06), registro público de empresas, escrituração, nome empresarial, prepostos e estabelecimento empresarial (aviamento, clientela e contrato de trespasse).",
    },
    {
        "nome": "Propriedade Industrial (Patentes e Marcas) e Contratos Empresariais",
        "area": "Direito Empresarial",
        "descricao": "Lei da Propriedade Industrial (Lei 9.279/1996): patentes de invenção e modelo de utilidade, desenho industrial, registro de marcas (alto renome e notoriamente conhecida) e concorrência desleal; contratos empresariais: franquia (Lei 13.966/19), arrendamento mercantil (leasing), alienação fiduciária, factoring e representação comercial.",
    },
    {
        "nome": "Direito Societário: Sociedades Simples, Limitada e Sociedades por Ações",
        "area": "Direito Empresarial",
        "descricao": "Sociedades em comum e em conta de participação, sociedade simples, sociedade limitada (unipessoal, quotas, administração, conselho fiscal, quóruns de deliberação e dissolução parcial) e Sociedades Anônimas e em Comandita por Ações (Lei 6.404/1976: valores mobiliários, órgãos, acionistas e operações societárias).",
    },
    {
        "nome": "Títulos de Crédito e Protesto Cambiário",
        "area": "Direito Empresarial",
        "descricao": "Princípios cambiários (cartularidade, literalidade e autonomia/abstração), endosso, aval, aceite, vencimento e prescrição; letra de câmbio, nota promissória, cheque (Lei 7.357/85), duplicata física e escritural (Lei 5.474/68 e Lei 13.775/18), cédulas de crédito e protesto de títulos (Lei 9.492/97).",
    },
    {
        "nome": "Recuperação Judicial, Extrajudicial e Falência (Lei nº 11.101/2005)",
        "area": "Direito Empresarial",
        "descricao": "Sujeitos abrangidos e excluídos da Lei 11.101/2005 (com reformas da Lei 14.112/2020), créditos sujeitos e extraconcursais, stay period, administrador judicial, plano de recuperação judicial e cram down, recuperação extrajudicial, decretação da falência, ordem de classificação dos créditos, ineficácia/revocatória, realização do ativo e fresh start.",
    },

    # 15. Direito Processual Civil — Anexo II (7 tópicos — 105 questões)
    {
        "nome": "Normas Fundamentais, Jurisdição, Competência e Cooperação Nacional",
        "area": "Direito Processual Civil",
        "descricao": "Normas fundamentais do CPC/2015, jurisdição, ação, arbitragem e mediação, limites da jurisdição nacional, competência interna absoluta e relativa, cláusula de eleição de foro (Lei 14.879/2024), modificação de competência (conexão e continência) e conflito de competência.",
    },
    {
        "nome": "Sujeitos do Processo, Honorários, Gratuidade, Litisconsórcio e Intervenção",
        "area": "Direito Processual Civil",
        "descricao": "Capacidade processual e postulatória, deveres das partes e litigância de má-fé, despesas, honorários de sucumbência (art. 85 do CPC) e gratuidade da justiça, sucessão e substituição, litisconsórcio, assistência, denunciação da lide, chamamento ao processo, incidente de desconsideração da personalidade jurídica (IDPJ) e amicus curiae.",
    },
    {
        "nome": "Atos Processuais, Prazos, Citação, Nulidades e Tutela Provisória",
        "area": "Direito Processual Civil",
        "descricao": "Forma, tempo e lugar dos atos processuais, negócio jurídico processual (art. 190), prazos, citação eletrônica e demais modalidades, cartas, intimações e nulidades; tutela provisória de urgência (antecipada e cautelar, antecedente e incidental, estabilização) e tutela da evidência.",
    },
    {
        "nome": "Procedimento Comum: Petição Inicial, Defesa do Réu, Saneamento e Provas",
        "area": "Direito Processual Civil",
        "descricao": "Petição inicial, pedido, indeferimento, improcedência liminar do pedido, audiência de conciliação ou mediação, contestação, reconvenção, revelia, providências preliminares, julgamento conforme o estado do processo, saneamento, teoria geral e distribuição dinâmica do ônus da prova, produção antecipada e provas em espécie.",
    },
    {
        "nome": "Sentença, Remessa Necessária, Coisa Julgada, Ação Rescisória e Precedentes",
        "area": "Direito Processual Civil",
        "descricao": "Elementos e efeitos da sentença, julgamento parcial do mérito, remessa necessária, coisa julgada material e formal, limites objetivos e subjetivos, ação rescisória, sistema de precedentes (art. 927 do CPC), Incidente de Resolução de Demandas Repetitivas (IRDR), IAC e Reclamação.",
    },
    {
        "nome": "Teoria Geral dos Recursos e Recursos em Espécie no CPC",
        "area": "Direito Processual Civil",
        "descricao": "Pressupostos recursais, preparo, efeitos, apelação, agravo de instrumento (art. 1.015 e taxatividade mitigada/STJ), agravo interno, embargos de declaração, recurso ordinário constitucional, recurso especial e recurso extraordinário (prequestionamento, repercussão geral e recursos repetitivos), agravo em REsp/RE e embargos de divergência.",
    },
    {
        "nome": "Cumprimento de Sentença, Execução, Procedimentos Especiais e Juizados Cíveis",
        "area": "Direito Processual Civil",
        "descricao": "Cumprimento de sentença definitivo e provisório (pagar quantia, alimentos, obrigação de fazer/entrega e Fazenda Pública), impugnação; execução de título extrajudicial, penhora, impenhorabilidade, fraude à execução e embargos à execução; ação de consignação, exigir contas, possessórias, monitória, procedimentos de família e Juizados Especiais Cíveis (Lei 9.099/95 e Lei 10.259/01).",
    },

    # 16. Direito Penal — Anexo II (6 tópicos — 90 questões)
    {
        "nome": "Princípios Penais, Aplicação da Lei Penal no Tempo e no Espaço",
        "area": "Direito Penal",
        "descricao": "Princípios constitucionais penais (legalidade, anterioridade, insignificância, lesividade, individualização), interpretação, conflito aparente de normas, tempo e lugar do crime, lei penal no tempo (abolitio criminis e novatio legis), territorialidade, extraterritorialidade, contagem de prazo e frações da pena.",
    },
    {
        "nome": "Teoria Geral do Delito: Tipicidade, Erro, Ilicitude, Culpabilidade e Iter Criminis",
        "area": "Direito Penal",
        "descricao": "Conduta, resultado, relação de causalidade e superveniência de causa independente, tipicidade formal e conglobante, dolo e culpa, crime consumado, tentativa, desistência voluntária, arrependimento eficaz, arrependimento posterior e crime impossível; erro de tipo, erro de proibição e descriminantes putativas; excludentes de ilicitude e elementos/excludentes da culpabilidade.",
    },
    {
        "nome": "Concurso de Pessoas, Teoria da Pena, Dosimetria e Extinção da Punibilidade",
        "area": "Direito Penal",
        "descricao": "Autoria, coautoria e participação, comunicabilidade de circunstâncias (art. 30 do CP), penas privativas de liberdade, regimes iniciais, penas restritivas de direitos e multa, sistema trifásico de dosimetria, concurso material, formal e crime continuado, sursis, livramento condicional, efeitos da condenação, reabilitação, medidas de segurança e prescrição/extinção da punibilidade.",
    },
    {
        "nome": "Crimes em Espécie I: Crimes contra a Pessoa, Dignidade Sexual e Família",
        "area": "Direito Penal",
        "descricao": "Crimes contra a vida (homicídio, feminicídio — Lei 14.994/2024, induzimento a suicídio/automutilação, infanticídio e aborto), lesões corporais, periclitação da vida/saúde, rixa, crimes contra a honra, crimes contra a liberdade individual e crimes contra a dignidade sexual (estupro, importunação sexual, estupro de vulnerável e registro não autorizado).",
    },
    {
        "nome": "Crimes em Espécie II: Crimes contra o Patrimônio, Fé Pública e Administração",
        "area": "Direito Penal",
        "descricao": "Furto, roubo, extorsão, extorsão mediante sequestro, dano, apropriação indébita, estelionato (inclusive fraude eletrônica e representação — art. 171, § 5º), receptação e escusas absolutórias (arts. 181 a 183); moeda falsa e falsidades documentais; peculato, concussão, corrupção passiva e ativa, prevaricação, desacato, denunciação caluniosa e favorecimento.",
    },
    {
        "nome": "Legislação Penal Extravagante e Execução Penal",
        "area": "Direito Penal",
        "descricao": "Lei de Drogas (Lei 11.343/06), Lei Maria da Penha (Lei 11.340/06), Crimes Hediondos (Lei 8.072/90), Estatuto do Desarmamento (Lei 10.826/03), Tortura (Lei 9.455/97), Racismo (Lei 7.716/89), Abuso de Autoridade (Lei 13.869/19), Organizações Criminosas (Lei 12.850/13), Lavagem de Capitais (Lei 9.613/98), Crimes de Trânsito e Lei de Execução Penal (Lei 7.210/84: progressão, regressão, remição, saída temporária e faltas graves).",
    },

    # 17. Direito Processual Penal — Anexo II (6 tópicos — 90 questões)
    {
        "nome": "Inquérito Policial, Acordo de Não Persecução Penal e Ação Penal",
        "area": "Direito Processual Penal",
        "descricao": "Sistema acusatório e juiz das garantias (STF), inquérito policial (instauração, características, acesso da defesa — Súmula Vinculante 14, indiciamento e arquivamento — art. 28 do CPP), Acordo de Não Persecução Penal — ANPP (art. 28-A), ação penal pública incondicionada, condicionada à representação e ação penal privada (decadência, renúncia, perdão e perempção).",
    },
    {
        "nome": "Jurisdição e Competência Processual Penal",
        "area": "Direito Processual Penal",
        "descricao": "Critérios de fixação de competência penal (ratione materiae, personae/foro por prerrogativa de função na jurisprudência atual do STF e ratione loci — lugar da infração, estelionato do art. 70, § 4º, do CPP), Justiça Federal vs. Estadual, conexão, continência, perpetuatio jurisdictionis e questões e processos incidentes.",
    },
    {
        "nome": "Teoria Geral da Prova, Cadeia de Custódia, Provas Ilícitas e Provas em Espécie",
        "area": "Direito Processual Penal",
        "descricao": "Sistemas de valoração da prova, vedação das provas ilícitas e ilícitas por derivação (teorias da fonte independente e descoberta inevitável), cadeia de custódia (arts. 158-A a 158-F), exame de corpo de delito, interrogatório, confissão, ofendido, testemunhas, reconhecimento de pessoas (art. 226/STJ), busca domiciliar e pessoal e interceptação telefônica (Lei 9.296/96).",
    },
    {
        "nome": "Prisão em Flagrante, Audiência de Custódia, Preventiva, Temporária e Cautelares",
        "area": "Direito Processual Penal",
        "descricao": "Disposições gerais sobre prisão, espécies de flagrante, audiência de custódia (art. 310 do CPP), requisitos e vedações da prisão preventiva, prisão domiciliar, prisão temporária (Lei 7.960/89 e teses do STF), medidas cautelares diversas da prisão (art. 319) e liberdade provisória com ou sem fiança.",
    },
    {
        "nome": "Procedimentos Comuns, JECRIM, Tribunal do Júri e Nulidades Processuais Penais",
        "area": "Direito Processual Penal",
        "descricao": "Citação e intimação no CPP, resposta à acusação, absolvição sumária (art. 397), procedimentos ordinário, sumário e sumaríssimo (Lei 9.099/95: composição civil, transação penal e suspensão condicional do processo), procedimento bifásico do Tribunal do Júri, emendatio e mutatio libelli, sentença e teoria das nulidades.",
    },
    {
        "nome": "Recursos Penais, Habeas Corpus, Revisão Criminal e Execução Penal Processual",
        "area": "Direito Processual Penal",
        "descricao": "Teoria geral dos recursos penais, proibição da reformatio in pejus direta e indireta, Recurso em Sentido Estrito (art. 581), Apelação, Embargos Infringentes e de Nulidade, Embargos de Declaração, Carta Testemunhável, Agravo em Execução (Lei 7.210/84), Revisão Criminal, Habeas Corpus e Mandado de Segurança em matéria penal.",
    },

    # 18. Direito Previdenciário (3 tópicos — 45 questões)
    {
        "nome": "Seguridade Social, Segurados, Qualidade de Segurado e Dependentes",
        "area": "Direito Previdenciário",
        "descricao": "Princípios constitucionais da seguridade social (arts. 194 a 204 da CF), filiação e inscrição, segurados obrigatórios do RGPS (empregado, doméstico, contribuinte individual, trabalhador avulso e segurado especial) e segurado facultativo, manutenção (período de graça) e perda da qualidade de segurado e classes de dependentes (Lei 8.213/91).",
    },
    {
        "nome": "Custeio da Seguridade Social e Salário de Contribuição",
        "area": "Direito Previdenciário",
        "descricao": "Fontes de financiamento da seguridade social (art. 195 da CF e Lei 8.212/91), contribuições das empresas, do empregador doméstico e dos segurados, conceito e parcelas integrantes e não integrantes do salário de contribuição (art. 28 da Lei 8.212/91), imunidades e decadência/prescrição das contribuições.",
    },
    {
        "nome": "Benefícios do RGPS, Carência, Acidente do Trabalho e BPC/LOAS",
        "area": "Direito Previdenciário",
        "descricao": "Períodos de carência e hipóteses de isenção, cálculo do salário de benefício, aposentadorias após a EC 103/2019 (programada, por incapacidade permanente, especial e da pessoa com deficiência), auxílio por incapacidade temporária, auxílio-acidente, acidente do trabalho e equiparados, pensão por morte, salário-maternidade, auxílio-reclusão, acumulação de benefícios e BPC/LOAS (Lei 8.742/93).",
    },

    # 19. Direito do Trabalho — Anexo II (5 tópicos — 75 questões)
    {
        "nome": "Princípios, Relação de Emprego, Sujeitos, Doméstico, Grupo Econômico e Terceirização",
        "area": "Direito do Trabalho",
        "descricao": "Princípios do Direito do Trabalho, relação de trabalho vs. relação de emprego (arts. 2º e 3º da CLT), empregado doméstico (LC 150/2015), trabalhador autônomo, eventual e avulso, estágio (Lei 11.788/08), grupo econômico, sucessão de empregadores, responsabilidade dos sócios retirantes e terceirização lícita e responsabilidade subsidiária.",
    },
    {
        "nome": "Contrato de Trabalho: Modalidades, Teletrabalho, Alteração, Suspensão e Interrupção",
        "area": "Direito do Trabalho",
        "descricao": "Contrato por prazo indeterminado e determinado (experiência e Lei 9.601/98), trabalho intermitente, tempo parcial, teletrabalho/home office (arts. 75-A a 75-F da CLT), empregado hipersuficiente (art. 444, parágrafo único), alteração contratual (art. 468), jus variandi, transferência e hipóteses de suspensão e interrupção do contrato.",
    },
    {
        "nome": "Jornada de Trabalho, Horas Extras, Banco de Horas, Intervalos e Férias",
        "area": "Direito do Trabalho",
        "descricao": "Duração do trabalho, horas in itinere, tempo à disposição, regime 12x36, horas extras, acordo de compensação e banco de horas, empregados excluídos do controle de jornada (art. 62 da CLT), sobreaviso e prontidão, trabalho noturno, intervalos intrajornada e interjornada, DSR e férias individuais e coletivas.",
    },
    {
        "nome": "Salário, Remuneração, Equiparação Salarial, Adicionais e FGTS",
        "area": "Direito do Trabalho",
        "descricao": "Salário e remuneração, gorjetas, parcelas salariais e indenizatórias (art. 457, § 2º), salário in natura, intangibilidade e descontos salariais, equiparação salarial (art. 461 da CLT), 13º salário, adicionais de insalubridade, periculosidade e transferência e regime do FGTS (Lei 8.036/90).",
    },
    {
        "nome": "Estabilidades, Extinção Contratual, Prescrição e Direito Coletivo do Trabalho",
        "area": "Direito do Trabalho",
        "descricao": "Garantias provisórias de emprego (gestante, acidentado, cipeiro, dirigente sindical), aviso prévio proporcional, modalidades de extinção (dispensa sem justa causa, justa causa do art. 482, rescisão indireta, culpa recíproca e acordo mútuo do art. 484-A), prazo de quitação (art. 477), prescrição bienal e quinquenal, organização sindical, ACT/CCT (prevalência do negociado sobre o legislado — arts. 611-A e 611-B) e direito de greve (Lei 7.783/89).",
    },

    # 20. Direito Processual do Trabalho — Anexo II (5 tópicos — 75 questões)
    {
        "nome": "Competência da Justiça do Trabalho, Partes, Jus Postulandi, Gratuidade e Honorários",
        "area": "Direito Processual do Trabalho",
        "descricao": "Organização e competência material e territorial da Justiça do Trabalho (art. 114 da CF e art. 651 da CLT), partes e procuradores, jus postulandi (art. 791 e Súmula 425/TST), benefícios da justiça gratuita (art. 790, §§ 3º e 4º), honorários advocatícios sucumbenciais (art. 791-A e ADI 5766/STF), honorários periciais e litigância de má-fé.",
    },
    {
        "nome": "Procedimentos Trabalhistas, Petição Inicial, Defesa e Audiência",
        "area": "Direito Processual do Trabalho",
        "descricao": "Atos, termos e prazos processuais, procedimentos ordinário, sumário/alçada e sumaríssimo (arts. 852-A a 852-I da CLT), requisitos da petição inicial e pedido líquido, desistência, exceção de incompetência territorial (art. 800), contestação, reconvenção e audiência trabalhista (arquivamento, revelia e confissão — art. 844 da CLT).",
    },
    {
        "nome": "Provas no Processo do Trabalho, Ônus da Prova, Perícia e Sentença",
        "area": "Direito Processual do Trabalho",
        "descricao": "Distribuição estática e dinâmica do ônus da prova (art. 818 da CLT), depoimento pessoal, limite de testemunhas por rito, prova documental e pericial, nulidades no processo do trabalho (princípio da transcendência e oportunidade — arts. 794 e 795) e sentença trabalhista.",
    },
    {
        "nome": "Recursos Trabalhistas, Prazos e Depósito Recursal / Garantia do Juízo",
        "area": "Direito Processual do Trabalho",
        "descricao": "Princípios recursais trabalhistas (irrecorribilidade imediata das interlocutórias — Súmula 214/TST), prazos uniformes de 8 dias, custas e depósito recursal (isenções, redução pela metade e substituição por seguro/fiança — art. 899, §§ 9º a 11), Recurso Ordinário, Recurso de Revista (transcendência e requisitos do art. 896), Embargos no TST, Agravo de Instrumento, Agravo de Petição e Embargos de Declaração.",
    },
    {
        "nome": "Execução Trabalhista, IDPJ e Procedimentos Especiais Trabalhistas",
        "area": "Direito Processual do Trabalho",
        "descricao": "Liquidação de sentença, execução de ofício (art. 878 da CLT), citação, garantia da execução, penhora, embargos à execução e impugnação, prescrição intercorrente (art. 11-A da CLT), IDPJ trabalhista (art. 855-A), inquérito judicial para apuração de falta grave, homologação de acordo extrajudicial (arts. 855-B a 855-E), ação rescisória, mandado de segurança e dissídio coletivo.",
    },
]


def get_area_por_topico(nome_topico: str) -> str:
    """Retorna a disciplina (área) correspondente ao tópico do edital, ou Ética e Estatuto da OAB como fallback."""
    nome_lower = (nome_topico or "").strip().lower()
    for item in TOPICOS_EDITAL_OAB:
        if item["nome"].lower() == nome_lower:
            return item["area"]
    # Busca parcial pelo nome da disciplina
    for disciplina in DISTRIBUICAO_1_FASE:
        if disciplina.lower() in nome_lower:
            return disciplina
    for item in TOPICOS_EDITAL_OAB:
        if nome_lower in item["nome"].lower() or item["nome"].lower() in nome_lower:
            return item["area"]
    return "Ética e Estatuto da OAB"


def get_descricao_topico(nome_topico: str) -> str:
    """Retorna a ementa oficial do edital associada ao tópico, se cadastrada."""
    nome_lower = (nome_topico or "").strip().lower()
    for item in TOPICOS_EDITAL_OAB:
        if item["nome"].lower() == nome_lower:
            return item["descricao"]
    return ""


def get_area_por_numero_questao(numero: int) -> str:
    """Retorna a disciplina da 1ª Fase correspondente à posição (1 a 80) no caderno Tipo 1 (Branca) da FGV."""
    for ini, fim, area in FAIXAS_CADERNO_1_FASE:
        if ini <= numero <= fim:
            return area
    return "Ética e Estatuto da OAB"


def get_exemplo_fgv_por_area(area: str) -> dict:
    """Retorna um exemplo real do 47º Exame da mesma disciplina (ou área correlata) para calibração few-shot."""
    if area in EXEMPLOS_ESTILO_FGV_47_EXAME:
        return EXEMPLOS_ESTILO_FGV_47_EXAME[area]
    correlatas = {
        "Direitos Humanos": "Direito Constitucional",
        "Direito Eleitoral": "Direito Constitucional",
        "Direito Internacional": "Direito Constitucional",
        "Direito Financeiro": "Direito Tributário",
        "Direito Ambiental": "Direito Administrativo",
        "Direito da Criança e do Adolescente": "Direito Civil",
        "Direito do Consumidor": "Direito Civil",
        "Direito Empresarial": "Direito Civil",
        "Direito Processual Penal": "Direito Penal",
        "Direito Previdenciário": "Direito do Trabalho",
        "Direito Processual do Trabalho": "Direito do Trabalho",
    }
    alvo = correlatas.get(area, "Direito Constitucional")
    return EXEMPLOS_ESTILO_FGV_47_EXAME[alvo]
