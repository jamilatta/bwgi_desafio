class computed_property(property):
    """
    Decorator de property com suporte a cache baseado em atributos dependentes.

    Ao contrário de `property`, essa versão não recalcula o valor em toda
    chamada. O valor é armazenado em cache e só é recalculado quando algum
    dos atributos declarados em `deps` for alterado.

    Exemplo:
        class Vector:
            def __init__(self, x, y):
                self.x, self.y = x, y

            @computed_property('x', 'y')
            def magnitude(self):
                return (self.x**2 + self.y**2) ** 0.5
    """
    def __init__(self, *deps):
        """
        Inicializa o decorator armazenando as dependências declaradas.

        Args:
            *deps (str): nomes de atributos que invalidam o cache
                         quando alterados.
        """
        self._deps = deps
        super().__init__(None)

    def __call__(self, func):
        """
        Recebe a função decorada (getter) e retorna uma instância de
        `computed_property_instance`, que implementa a lógica de cache.

        Args:
            func (callable): função getter decorada.

        Returns:
            computed_property_instance: property com cache baseado em deps.
        """
        return computed_property_instance(func, self._deps)


class computed_property_instance(property):
    """
    Implementação real da property com cache de valor.

    Armazena em cache o valor retornado pela função `fget` enquanto os
    atributos dependentes não sofrerem alteração. Caso contrário, o valor
    é recalculado na próxima chamada.
    """
    def __init__(self, fget, deps, fset=None, fdel=None, doc=None):
        """
        Inicializa a property com suporte a cache.

        Args:
            fget (callable): função getter.
            deps (tuple[str]): nomes dos atributos dependentes.
            fset (callable, opcional): setter associado.
            fdel (callable, opcional): deleter associado.
            doc (str, opcional): docstring da property.
        """
        self._deps = deps or ()
        super().__init__(fget, fset, fdel, doc)

    def __get__(self, obj, objtype=None):
        """
        Retorna o valor da property, utilizando o cache se possível.

        Se os atributos dependentes não foram alterados desde a última
        chamada, retorna o valor em cache. Caso contrário, recalcula e
        atualiza o cache.

        Args:
            obj (object): instância do objeto que acessa a property.
            objtype (type, opcional): classe do objeto.

        Returns:
            qualquer: valor da property.
        """
        if obj is None:
            return self

        # cache
        cache = obj.__dict__.setdefault("_computed_cache", {})
        state = obj.__dict__.setdefault("_computed_state", {})

        # estado atual dos atributos dependentes
        current_deps = {
            dep: getattr(obj, dep, None) for dep in self._deps
        }

        # se não houver cache ou se algum dep mudou, recalcula
        if (self.fget not in cache) or (state.get(self.fget) != current_deps):
            value = self.fget(obj)
            cache[self.fget] = value
            state[self.fget] = current_deps
        return cache[self.fget]

    def __set__(self, obj, value):
        """
        Define o valor da property chamando o setter associado, se existir.

        Também invalida o cache para garantir consistência.

        Args:
            obj (object): instância do objeto que acessa a property.
            value (qualquer): valor a ser definido.

        Raises:
            AttributeError: se não houver setter definido.
        """
        if self.fset is None:
            raise AttributeError("can't set attribute")
        obj.__dict__.get("_computed_cache", {}).pop(self.fget, None)
        return self.fset(obj, value)

    def __delete__(self, obj):
        """
        Remove o valor da property chamando o deleter associado, se existir.

        Também invalida o cache para garantir consistência.

        Args:
            obj (object): instância do objeto que acessa a property.

        Raises:
            AttributeError: se não houver deleter definido.
        """
        if self.fdel is None:
            raise AttributeError("can't delete attribute")
        obj.__dict__.get("_computed_cache", {}).pop(self.fget, None)
        return self.fdel(obj)

    def setter(self, fset):
        """
        Define o setter da property, mantendo as dependências e docstring.

        Args:
            fset (callable): função setter.

        Returns:
            computed_property_instance: nova property com setter definido.
        """
        return computed_property_instance(self.fget, self._deps, fset, self.fdel, self.__doc__)

    def deleter(self, fdel):
        """
        Define o deleter da property, mantendo as dependências e docstring.

        Args:
            fdel (callable): função deleter.

        Returns:
            computed_property_instance: nova property com deleter definido.
        """
        return computed_property_instance(self.fget, self._deps, self.fset, fdel, self.__doc__)


def computed_property_decorator(*deps):
    """
    Atalho para declarar uma `computed_property`.

    Exemplo:
        class Circle:
            def __init__(self, r):
                self.r = r

            @computed_property_decorator('r')
            def area(self):
                return 3.14 * self.r**2
    """
    return computed_property(*deps)
