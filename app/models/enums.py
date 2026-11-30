from enum import StrEnum


class Perfil(StrEnum):
    ADMIN = "admin"
    AUTOR = "autor"


class FormatoAula(StrEnum):
    PRESENCIAL = "presencial"
    EAD = "EAD"
    SEMIPRESENCIAL = "semipresencial"


class Turno(StrEnum):
    VESPERTINO = "vespertino"
    NOTURNO = "noturno"


class TipoQuestao(StrEnum):
    ABERTA = "aberta"
    MULTIPLA_ESCOLHA = "multipla_escolha"


class Dificuldade(StrEnum):
    FACIL = "facil"
    MEDIA = "media"
    DIFICIL = "dificil"


class TipoAvaliacao(StrEnum):
    AV1 = "AV1"
    AV1_SEGUNDA_CHAMADA = "AV1-SEGUNDA-CHAMADA"
    AV1_ADAPTADA = "AV1-ADAPTADA"
    AV1_ADAPTADA_SEGUNDA_CHAMADA = "AV1-ADAPTADA-SEGUNDA-CHAMADA"
    AV2 = "AV2"
    AV2_SEGUNDA_CHAMADA = "AV2-SEGUNDA-CHAMADA"
    AV2_ADAPTADA = "AV2-ADAPTADA"
    AV2_ADAPTADA_SEGUNDA_CHAMADA = "AV2-ADAPTADA-SEGUNDA-CHAMADA"
    FINAL = "FINAL"
    FINAL_SEGUNDA_CHAMADA = "FINAL-SEGUNDA-CHAMADA"
    FINAL_ADAPTADA = "FINAL-ADAPTADA"
    FINAL_ADAPTADA_SEGUNDA_CHAMADA = "FINAL-ADAPTADA-SEGUNDA-CHAMADA"
