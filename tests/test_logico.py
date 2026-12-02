from eduruta.logico import BaseConocimiento, Var, consultar

def test_motor_logico_abuelo():
    kb = BaseConocimiento()
    kb.hecho("padre", "Juan", "Pedro")
    kb.hecho("padre", "Pedro", "Ana")
    
    X = Var("X")
    Y = Var("Y")
    Z = Var("Z")
    kb.regla(("abuelo", X, Z), ("padre", X, Y), ("padre", Y, Z))
    
    # Consultar quién es abuelo de Ana
    resultado = consultar(kb, [("abuelo", X, "Ana")], (X,))
    assert resultado == (("Juan",),)