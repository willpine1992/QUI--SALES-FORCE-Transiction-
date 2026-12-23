"""Conteúdo fixo do plano de transição: fases, itens e metas."""
import datetime as dt

DEADLINE = dt.date(2027, 9, 23)   # prazo da Meta 1
INICIO = dt.date(2026, 12, 21)    # segunda-feira da semana em que o plano começou
META_EXTRA = 5000                 # R$/mês de renda extra (Meta 1)
META_EXTERIOR = 5000              # US$ ou €/mês (Meta 2)
SALARIO_ATUAL = 5200

STATUS = ["Mapeada", "Aplicada", "Entrevista", "Proposta", "Fechada", "Perdida"]
TIPOS = ["Freelance", "PJ meio período", "CLT", "Internacional"]
MOEDAS = ["BRL", "USD", "EUR"]

PHASES = [
    dict(id="f0", nome="Preparação", periodo="dez–jan", inicio=dt.date(2026, 12, 23), fim=dt.date(2027, 1, 10),
         objetivo="Montar a base: contrato, ferramentas, rotina e diagnóstico.",
         itens=[
             ("f0-1", "Ler o contrato atual: cláusula de exclusividade ou conflito de interesse", "Define se o 2º trabalho pode ser PJ, CLT ou só freela"),
             ("f0-2", "Criar conta no Trailhead e deixar o perfil Trailblazer público", ""),
             ("f0-3", "Criar uma Developer Edition org gratuita", ""),
             ("f0-4", "Criar GitHub e instalar VS Code, Salesforce CLI e Salesforce Extension Pack", ""),
             ("f0-5", "Bloquear na agenda 1h30 por dia útil + 4h no sábado", "≈ 11h por semana"),
             ("f0-6", "Fazer um teste de nível de inglês e anotar o resultado", "ex.: EF SET, gratuito"),
             ("f0-7", "Entrar na Trailblazer Community Brasil e em grupos Salesforce no LinkedIn", ""),
             ("f0-8", "Começar inglês diário: 20 min de escuta ou leitura técnica", "Segue durante todo o plano"),
         ]),
    dict(id="f1", nome="Plataforma (Admin)", periodo="jan–mar", inicio=dt.date(2027, 1, 11), fim=dt.date(2027, 3, 31),
         objetivo="Entender como o Salesforce guarda dados e automatiza sem código. Fechar com a certificação Administrator.",
         itens=[
             ("f1-1", "Trail Admin Beginner", ""),
             ("f1-2", "Trail Admin Intermediate", ""),
             ("f1-3", "Data Modeling: objetos, campos, relacionamentos", ""),
             ("f1-4", "Segurança: perfis, permission sets, regras de compartilhamento", ""),
             ("f1-5", "Automação com Flow (Record-Triggered e Screen Flows)", ""),
             ("f1-6", "Relatórios e dashboards", ""),
             ("f1-7", "Lógica de programação com Java básico (≈ 20h)", "Apex é muito parecido com Java"),
             ("f1-8", "SQL básico (≈ 8h)", "Ponte direta para o SOQL"),
             ("f1-9", "Projeto 1 \"LabTrack\": Amostra, Análise, Equipamento e Laudo, com flows e relatórios", "Portfólio com cara de laboratório"),
             ("f1-10", "Simulados de Admin até acertar 80% ou mais", ""),
             ("f1-11", "Certificação Salesforce Administrator", "Meta: até 31 mar · ≈ US$ 200"),
         ]),
    dict(id="f2", nome="Código (Developer)", periodo="abr–jun", inicio=dt.date(2027, 4, 1), fim=dt.date(2027, 6, 30),
         objetivo="Apex, SOQL, testes e LWC. Fechar com a Platform Developer I.",
         itens=[
             ("f2-1", "Apex Basics & Database + SOQL/SOSL", ""),
             ("f2-2", "Triggers: padrão bulk e trigger handler", ""),
             ("f2-3", "Testes Apex: cobertura de 75% ou mais e boas práticas", ""),
             ("f2-4", "Apex assíncrono: Future, Queueable, Batch, Schedulable", ""),
             ("f2-5", "Integrações: callouts REST e Named Credentials", ""),
             ("f2-6", "JavaScript moderno, ES6+ (≈ 20h)", ""),
             ("f2-7", "Lightning Web Components: básico e LWC chamando Apex", ""),
             ("f2-8", "Pelo menos 2 superbadges (Apex e LWC)", "Provam prática para recrutadores"),
             ("f2-9", "Projeto 2 \"LabTrack v2\": trigger de não-conformidade, painel LWC e testes", "No GitHub, README em inglês"),
             ("f2-10", "Simulados de PD1 até acertar 80% ou mais", ""),
             ("f2-11", "Certificação Platform Developer I", "Meta: até 30 jun · ≈ US$ 200"),
         ]),
    dict(id="f3", nome="Primeira renda extra", periodo="jun–set", inicio=dt.date(2027, 6, 1), fim=dt.date(2027, 9, 23),
         objetivo="Transformar certificações e portfólio em contrato: +R$ 5.000/mês até 23 de setembro.",
         itens=[
             ("f3-1", "LinkedIn reposicionado, em PT e EN", "\"Salesforce Developer · Admin certified · background em laboratório\""),
             ("f3-2", "Currículo de 1 página em PT e EN", ""),
             ("f3-3", "Perfis em Upwork, Workana e 99Freelas", ""),
             ("f3-4", "Listar 30 consultorias parceiras Salesforce no Brasil e contatar todas", "Foco em PJ meio período e alocação"),
             ("f3-5", "Ritmo de prospecção: 5 contatos ou propostas por semana", "Registre tudo no funil"),
             ("f3-6", "Projeto real voluntário para uma ONG", "Experiência que conta no currículo"),
             ("f3-7", "Primeiro trabalho pago, de qualquer valor", "Meta: até 31 jul"),
             ("f3-8", "Revisão em agosto: funil fraco? Ativar o plano B de química", ""),
             ("f3-9", "Renda extra somando R$ 5.000/mês ou mais", "Meta: até 23 set"),
         ]),
    dict(id="f4", nome="Internacional", periodo="set/27 → 2028", inicio=dt.date(2027, 9, 24), fim=dt.date(2028, 6, 30),
         objetivo="Subir de nível e de moeda até US$ ou € 5.000/mês.",
         itens=[
             ("f4-1", "Inglês: conversação 2 a 3 vezes por semana até B2+/C1", ""),
             ("f4-2", "Certificação Platform Developer II ou JavaScript Developer I", ""),
             ("f4-3", "Escolher um nicho: Life Sciences Cloud ou Manufacturing Cloud", "Onde a química pesa a favor"),
             ("f4-4", "Acumular 12 meses de projetos reais com resultados mensuráveis", ""),
             ("f4-5", "Abrir ou ajustar CNPJ e contabilidade para receber do exterior", ""),
             ("f4-6", "Candidaturas a vagas remotas internacionais", "Contrato direto ou plataformas de contratação global"),
             ("f4-7", "Primeiro contrato de US$ ou € 5.000/mês ou mais", ""),
             ("f4-8", "Cumprir a regra de saída: 3 meses de renda + reserva de 6 meses", "Só então sair do emprego atual"),
         ]),
]

ALL_ITEMS = [(p["id"], k[0], k[1], k[2]) for p in PHASES for k in p["itens"]]
