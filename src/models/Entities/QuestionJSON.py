class QuestionJSON:
    def __init__(self, id=None, question=None, type=None, options=None, sub_options=None):
        self._id = id
        self._question = question
        self._type = type
        self._options = options if options is not None else []
        self._sub_options = sub_options if sub_options is not None else []

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        self._id = value

    @property
    def question(self):
        return self._question

    @question.setter
    def question(self, value):
        self._question = value

    @property
    def type(self):
        return self._type

    @type.setter
    def type(self, value):
        self._type = value

    @property
    def options(self):
        return self._options

    @options.setter
    def options(self, value):
        self._options = value

    @property
    def sub_options(self):
        return self._sub_options

    @sub_options.setter
    def sub_options(self, value):
        self._sub_options = value
