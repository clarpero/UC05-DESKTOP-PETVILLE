-- =====================================================================
-- PetVille - MVP de agendamento de banho e tosa
-- Estrutura do banco (MySQL 8; também roda no MariaDB)
--
-- Tabelas: cliente, pet, servico, funcionario, agendamento,
--          historico_agendamento
-- Visões:  vw_faltas_por_cliente (RF04), vw_historico_cliente (RN06)
--
-- Este arquivo cria só a estrutura e os dados obrigatórios (serviços).
-- Os dados de demonstração ficam em dados_ficticios.sql.
--
-- Os valores dos ENUMs estão sem acento (cao, medio, concluido) para
-- evitar problemas de codificação entre o banco e a aplicação.
-- =====================================================================

SET NAMES utf8mb4;  -- o arquivo está em UTF-8: evita acentos trocados na importação

DROP DATABASE IF EXISTS petville;
CREATE DATABASE petville
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE petville;

-- ---------------------------------------------------------------------
-- cliente (tutor)
-- RF01: busca por nome e telefone -> índices
-- RF06: nome e telefone obrigatórios; CPF e email opcionais
--       (dados antigos incompletos). CPF único, só números.
-- ---------------------------------------------------------------------
CREATE TABLE cliente (
  id_cliente  INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome        VARCHAR(100) NOT NULL,
  telefone    VARCHAR(20)  NOT NULL,
  cpf         CHAR(11)     NULL,
  email       VARCHAR(120) NULL,
  criado_em   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id_cliente),
  CONSTRAINT uq_cliente_cpf UNIQUE (cpf),
  INDEX idx_cliente_nome (nome),
  INDEX idx_cliente_telefone (telefone)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- pet
-- RN01: todo pet pertence a um cliente (FK obrigatória)
-- RF02: nome, espécie, porte obrigatórios; raça e nascimento opcionais
-- RF01: busca pelo nome do pet -> índice
-- ---------------------------------------------------------------------
CREATE TABLE pet (
  id_pet           INT UNSIGNED NOT NULL AUTO_INCREMENT,
  id_cliente       INT UNSIGNED NOT NULL,
  nome             VARCHAR(60)  NOT NULL,
  especie          ENUM('cao', 'gato') NOT NULL,
  porte            ENUM('pequeno', 'medio', 'grande') NOT NULL,
  raca             VARCHAR(60)  NULL,
  data_nascimento  DATE         NULL,
  criado_em        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id_pet),
  INDEX idx_pet_nome (nome),
  CONSTRAINT fk_pet_cliente
    FOREIGN KEY (id_cliente) REFERENCES cliente (id_cliente)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- servico
-- RF07: banho, tosa ou banho + tosa
-- A duração permite calcular horários livres (RF03) e choque de
-- horário (RN03).
-- ---------------------------------------------------------------------
CREATE TABLE servico (
  id_servico       INT UNSIGNED      NOT NULL AUTO_INCREMENT,
  nome             VARCHAR(40)       NOT NULL,
  duracao_minutos  SMALLINT UNSIGNED NOT NULL,
  PRIMARY KEY (id_servico),
  CONSTRAINT uq_servico_nome UNIQUE (nome),
  CONSTRAINT ck_servico_duracao CHECK (duracao_minutos > 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- funcionario
-- Atendentes (recepção), tosadores e veterinário na mesma tabela.
-- - Os tosadores fazem banho e tosa (a mesma equipe atende os dois
--   serviços, segundo a fala do João). Só eles podem ser o
--   profissional de um agendamento: validado na aplicação.
-- - lider: só um atendente pode ser o líder (o responsável pela
--   agenda, segundo o e-mail da Sprint 02). A coluna lider_unico vale
--   1 para o líder e NULL para os outros; como o UNIQUE aceita vários
--   NULL, o banco recusa um segundo líder.
-- - veterinario: cadastrado como funcionário, mas fora do MVP (o
--   sistema só agenda banho e tosa). Não recebe agendamentos.
-- - ativo: permite desligar alguém sem apagar o histórico. Quem está
--   inativo não consegue entrar no sistema.
-- - email: usado para entrar no sistema (login). Único.
-- - senha_hash e sal: a senha nunca é guardada. Guardamos só o resumo
--   PBKDF2-SHA256 (200 mil voltas) e o sal aleatório (ver seguranca.py).
-- ---------------------------------------------------------------------
CREATE TABLE funcionario (
  id_funcionario  INT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome            VARCHAR(100) NOT NULL,
  funcao          ENUM('atendente', 'tosador', 'veterinario') NOT NULL,
  email           VARCHAR(120) NOT NULL,
  senha_hash      CHAR(64)     NOT NULL,
  sal             CHAR(32)     NOT NULL,
  lider           BOOLEAN      NOT NULL DEFAULT FALSE,
  ativo           BOOLEAN      NOT NULL DEFAULT TRUE,
  lider_unico     TINYINT GENERATED ALWAYS AS (IF(lider, 1, NULL)) STORED,
  PRIMARY KEY (id_funcionario),
  CONSTRAINT uq_funcionario_email UNIQUE (email),
  CONSTRAINT uq_funcionario_lider UNIQUE (lider_unico),
  CONSTRAINT ck_funcionario_lider CHECK (lider = FALSE OR funcao = 'atendente')
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- agendamento
-- RN02: um pet por agendamento (o cliente vem do pet, sem duplicar)
-- RN05: status
-- id_profissional: precisa ser um tosador ativo (validado na aplicação)
-- RF04 / remarcação: o horário antigo fica com status 'remarcado' e o
--   novo guarda o id do antigo em id_agendamento_origem (único: cada
--   agendamento só pode ser remarcado uma vez).
-- RN04: sem exclusão -> FKs com ON DELETE RESTRICT, e a aplicação não
--   oferece "apagar", só cancelar.
-- RN03 (choque de horário): verificado na aplicação antes de salvar,
--   com a consulta de exemplo no fim deste arquivo. Um UNIQUE em
--   (id_profissional, data_hora_inicio) não serve: um horário
--   cancelado continuaria bloqueando a vaga, e serviços de durações
--   diferentes podem se sobrepor sem começar no mesmo minuto.
-- ---------------------------------------------------------------------
CREATE TABLE agendamento (
  id_agendamento         INT UNSIGNED NOT NULL AUTO_INCREMENT,
  id_pet                 INT UNSIGNED NOT NULL,
  id_servico             INT UNSIGNED NOT NULL,
  id_profissional        INT UNSIGNED NOT NULL,
  data_hora_inicio       DATETIME     NOT NULL,
  status                 ENUM('agendado', 'confirmado', 'remarcado',
                              'faltou', 'cancelado', 'concluido')
                         NOT NULL DEFAULT 'agendado',
  id_agendamento_origem  INT UNSIGNED NULL,
  observacao             VARCHAR(255) NULL,
  criado_em              DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id_agendamento),
  CONSTRAINT uq_agendamento_origem UNIQUE (id_agendamento_origem),
  INDEX idx_agendamento_dia (data_hora_inicio),
  INDEX idx_agendamento_profissional (id_profissional, data_hora_inicio),
  CONSTRAINT fk_agendamento_pet
    FOREIGN KEY (id_pet) REFERENCES pet (id_pet)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_agendamento_servico
    FOREIGN KEY (id_servico) REFERENCES servico (id_servico)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_agendamento_profissional
    FOREIGN KEY (id_profissional) REFERENCES funcionario (id_funcionario)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_agendamento_origem
    FOREIGN KEY (id_agendamento_origem) REFERENCES agendamento (id_agendamento)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- historico_agendamento
-- RF08 / RN04: toda mudança de status registra quem fez e quando
-- (inclusive confirmação, falta e cancelamento). Na criação do
-- agendamento, status_anterior fica NULL.
-- ---------------------------------------------------------------------
CREATE TABLE historico_agendamento (
  id_historico     INT UNSIGNED NOT NULL AUTO_INCREMENT,
  id_agendamento   INT UNSIGNED NOT NULL,
  id_funcionario   INT UNSIGNED NOT NULL,
  status_anterior  ENUM('agendado', 'confirmado', 'remarcado',
                        'faltou', 'cancelado', 'concluido') NULL,
  status_novo      ENUM('agendado', 'confirmado', 'remarcado',
                        'faltou', 'cancelado', 'concluido') NOT NULL,
  data_hora        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  motivo           VARCHAR(255) NULL,
  PRIMARY KEY (id_historico),
  INDEX idx_historico_agendamento (id_agendamento, data_hora),
  CONSTRAINT fk_historico_agendamento
    FOREIGN KEY (id_agendamento) REFERENCES agendamento (id_agendamento)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_historico_funcionario
    FOREIGN KEY (id_funcionario) REFERENCES funcionario (id_funcionario)
    ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- Visões
-- ---------------------------------------------------------------------

-- RF04: faltas por cliente (somando todos os pets do cliente)
CREATE VIEW vw_faltas_por_cliente AS
SELECT
  c.id_cliente,
  c.nome      AS cliente,
  c.telefone,
  COUNT(a.id_agendamento) AS total_faltas
FROM cliente c
JOIN pet p         ON p.id_cliente = c.id_cliente
JOIN agendamento a ON a.id_pet = p.id_pet
WHERE a.status = 'faltou'
GROUP BY c.id_cliente, c.nome, c.telefone;

-- RN06: histórico de atendimento do cliente, pet a pet
CREATE VIEW vw_historico_cliente AS
SELECT
  c.id_cliente,
  c.nome            AS cliente,
  p.nome            AS pet,
  s.nome            AS servico,
  f.nome            AS profissional,
  a.id_agendamento,
  a.data_hora_inicio,
  a.status
FROM agendamento a
JOIN pet p         ON p.id_pet = a.id_pet
JOIN cliente c     ON c.id_cliente = p.id_cliente
JOIN servico s     ON s.id_servico = a.id_servico
JOIN funcionario f ON f.id_funcionario = a.id_profissional;

-- ---------------------------------------------------------------------
-- Dados obrigatórios: serviços
-- As durações são exemplos; confirme os tempos reais com a PetVille.
-- ---------------------------------------------------------------------
INSERT INTO servico (nome, duracao_minutos) VALUES
  ('Banho', 60),
  ('Tosa', 60),
  ('Banho + tosa', 90);

-- ---------------------------------------------------------------------
-- Consultas úteis (exemplos para a aplicação)
-- ---------------------------------------------------------------------

-- RF04: clientes que mais faltaram
-- SELECT * FROM vw_faltas_por_cliente ORDER BY total_faltas DESC;

-- RN06: histórico de um cliente
-- SELECT * FROM vw_historico_cliente WHERE id_cliente = 1
-- ORDER BY data_hora_inicio DESC;

-- RF03: agenda do dia por horário
-- SELECT a.data_hora_inicio, p.nome AS pet, c.nome AS cliente,
--        s.nome AS servico, f.nome AS profissional, a.status
-- FROM agendamento a
-- JOIN pet p ON p.id_pet = a.id_pet
-- JOIN cliente c ON c.id_cliente = p.id_cliente
-- JOIN servico s ON s.id_servico = a.id_servico
-- JOIN funcionario f ON f.id_funcionario = a.id_profissional
-- WHERE DATE(a.data_hora_inicio) = '2026-11-28'
-- ORDER BY a.data_hora_inicio;

-- RN03: antes de salvar, conferir choque de horário do profissional.
-- Troque @prof, @inicio e @fim pelos dados do novo agendamento
-- (@fim = @inicio + duração do serviço). Se o resultado for maior que
-- zero, o horário está ocupado. Só 'agendado' e 'confirmado' ocupam a
-- vaga; falta, cancelamento e remarcação liberam o horário para encaixe.
-- SELECT COUNT(*) AS conflitos
-- FROM agendamento a
-- JOIN servico s ON s.id_servico = a.id_servico
-- WHERE a.id_profissional = @prof
--   AND a.status IN ('agendado', 'confirmado')
--   AND a.data_hora_inicio < @fim
--   AND DATE_ADD(a.data_hora_inicio, INTERVAL s.duracao_minutos MINUTE) > @inicio;

-- RF09: outros agendamentos do mesmo cliente no mesmo dia
-- SELECT a.id_agendamento, p.nome AS pet, a.data_hora_inicio, a.status
-- FROM agendamento a
-- JOIN pet p ON p.id_pet = a.id_pet
-- WHERE p.id_cliente = 1
--   AND DATE(a.data_hora_inicio) = '2026-11-28'
--   AND a.status IN ('agendado', 'confirmado');
