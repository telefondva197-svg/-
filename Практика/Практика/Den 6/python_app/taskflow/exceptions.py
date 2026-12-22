class TaskFlowError(Exception):
    """Базовая ошибка приложения."""


class ValidationError(TaskFlowError):
    pass


class TaskNotFoundError(TaskFlowError):
    pass


class StorageError(TaskFlowError):
    pass
