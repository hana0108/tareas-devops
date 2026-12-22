def crear(client, **datos):
    datos.setdefault("titulo", "Aprender Docker")
    return client.post("/tareas", json=datos)


def test_salud(client):
    respuesta = client.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}


def test_listo_con_base_de_datos(client):
    assert client.get("/listo").json() == {"estado": "listo"}


def test_version(client):
    assert "version" in client.get("/version").json()


def test_crear_tarea(client):
    respuesta = crear(client, descripcion="Capítulo 6")
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["id"] == 1
    assert cuerpo["titulo"] == "Aprender Docker"
    assert cuerpo["completada"] is False


def test_titulo_vacio_es_rechazado(client):
    assert crear(client, titulo="   ").status_code == 422


def test_titulo_demasiado_largo_es_rechazado(client):
    assert crear(client, titulo="x" * 121).status_code == 422


def test_listar_tareas(client):
    crear(client, titulo="Una")
    crear(client, titulo="Dos")
    respuesta = client.get("/tareas")
    assert respuesta.status_code == 200
    assert [t["titulo"] for t in respuesta.json()] == ["Una", "Dos"]


def test_consultar_tarea(client):
    crear(client)
    assert client.get("/tareas/1").json()["titulo"] == "Aprender Docker"


def test_consultar_tarea_inexistente(client):
    respuesta = client.get("/tareas/999")
    assert respuesta.status_code == 404
    assert "999" in respuesta.json()["detail"]


def test_reemplazar_tarea(client):
    crear(client)
    respuesta = client.put("/tareas/1", json={"titulo": "Nuevo", "completada": True})
    assert respuesta.status_code == 200
    assert respuesta.json()["titulo"] == "Nuevo"
    assert respuesta.json()["completada"] is True


def test_modificar_parcialmente(client):
    crear(client)
    respuesta = client.patch("/tareas/1", json={"completada": True})
    assert respuesta.status_code == 200
    assert respuesta.json()["completada"] is True
    assert respuesta.json()["titulo"] == "Aprender Docker"


def test_patch_rechaza_null_en_titulo(client):
    crear(client)
    assert client.patch("/tareas/1", json={"titulo": None}).status_code == 422


def test_eliminar_tarea(client):
    crear(client)
    assert client.delete("/tareas/1").status_code == 204
    assert client.get("/tareas/1").status_code == 404


def test_eliminar_tarea_inexistente(client):
    assert client.delete("/tareas/42").status_code == 404
