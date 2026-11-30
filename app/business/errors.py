class BusinessError(Exception):
    pass


class CredenciaisInvalidas(BusinessError):
    pass


class Proibido(BusinessError):
    pass


class NaoEncontrado(BusinessError):
    pass


class Conflito(BusinessError):
    pass


class RegraInvalida(BusinessError):
    pass


class ConfiguracaoIndisponivel(BusinessError):
    pass
