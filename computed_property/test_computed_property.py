from math import sqrt

from computed_property import computed_property


class Vector:
    def __init__(self, x, y, z, color=None):
        self.x, self.y, self.z = x, y, z
        self.color = color

    @computed_property('x', 'y', 'z')
    def magnitude(self):
        """Magnitude of the vector"""
        print("computing magnitude")
        return sqrt(self.x**2 + self.y**2 + self.z**2)


class Circle:
    def __init__(self, radius=1):
        self.radius = radius

    @computed_property('radius')
    def diameter(self):
        """Circle diameter from radius"""
        return self.radius * 2

    @diameter.setter
    def diameter(self, diameter):
        self.radius = diameter / 2

    @diameter.deleter
    def diameter(self):
        self.radius = 0


def test_vector_cache_and_invalidation(capsys):
    """Testa se a property cacheia o valor e só recomputa quando dependências mudam."""
    v = Vector(3, 4, 0)

    # primeira chamada -> deve computar
    out = v.magnitude
    captured = capsys.readouterr()
    assert out == 5
    assert "computing magnitude" in captured.out

    # segunda chamada -> cache, não deve imprimir
    out = v.magnitude
    captured = capsys.readouterr()
    assert out == 5
    assert "computing magnitude" not in captured.out

    # alterar atributo independente (color) -> cache mantido
    v.color = "blue"
    out = v.magnitude
    captured = capsys.readouterr()
    assert out == 5
    assert "computing magnitude" not in captured.out

    # alterar dependência (y) -> deve recomputar
    v.y = 10
    out = v.magnitude
    captured = capsys.readouterr()
    assert out == sqrt(3**2 + 10**2 + 0**2)
    assert "computing magnitude" in captured.out


def test_circle_property_behavior():
    """Testa getter, setter e deleter funcionando corretamente com computed_property."""
    c = Circle()
    # getter
    assert c.diameter == 2

    # setter ajusta radius
    c.diameter = 10
    assert c.radius == 5

    # deleter zera radius
    del c.diameter
    assert c.radius == 0


def test_missing_dependencies():
    """Testa se dependências inexistentes são ignoradas sem quebrar a property."""
    class Dummy:
        def __init__(self):
            self.a = 1

        @computed_property('a', 'b')  # b não existe
        def value(self):
            return self.a * 2

    d = Dummy()
    assert d.value == 2

    # mudar "a" invalida
    d.a = 5
    assert d.value == 10

    # mudar "b" não existe → ignorado, não deve quebrar
    d.b = 99
    assert d.value == 10


def test_docstring_preserved():
    """Testa se a docstring da função original é preservada na property."""
    class Circle:
        def __init__(self, radius=1):
            self.radius = radius

        @computed_property('radius')
        def diameter(self):
            """Circle diameter from radius"""
            return self.radius * 2

    # A docstring da property deve ser igual à da função original
    assert Circle.diameter.__doc__ == "Circle diameter from radius"
