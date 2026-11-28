# Enviar un agente de IA

[English](CONTRIBUTING.md) · **Español**

> **Importante: enviar un agente no lo publica.** Un bot lo comprueba y después el responsable lo **revisa a mano** siguiendo [REVIEW.md](REVIEW.md) y charlando con él un rato. La revisión puede tardar días, te pueden pedir cambios y un agente puede no aceptarse. Solo se publican agentes **aptos para todos, también para niños.**

## 1. Haz el agente

**En Offlined (lo más fácil):**
1. Créalo en «Agentes» → «Mis agentes» → «Nuevo agente», en tu idioma. Charla con él hasta que conteste como quieres.
2. Ábrelo otra vez y pulsa **«Exportar para compartir»**. Offlined lo traduce a los otros 9 idiomas con su modelo de IA local y te enseña el resultado para que lo revises. Después guarda el archivo `.json` (y el avatar como `.png`) en tu carpeta `Exports\Community`. Todo sin conexión: Offlined no se conecta a GitHub ni envía nada. Si quieres compartirlo, lo subes tú desde tu ordenador con el formulario (paso 3).

**A mano o con un asistente de IA:** sigue [kit/FORMAT.md](kit/FORMAT.md) o usa [kit/PROMPT.md](kit/PROMPT.md).

## 2. Compruébalo

Abre el [comprobador web](https://aruvaro-chulvi.github.io/OfflinedAgents/kit/check.html) y carga tu archivo (no sale de tu navegador), o ejecuta `python kit/agents_check.py check mi_agente.json --avatar=avatar.png`.

## 3. Envíalo

Abre un issue [**Nuevo agente de IA**](https://github.com/Aruvaro-Chulvi/OfflinedAgents/issues/new?template=new-agent.yml), arrastra tu archivo `.json`, añade el avatar si lo tienes, elige la licencia y marca las casillas. Necesitas una cuenta (gratuita) de GitHub.

El bot contesta en un par de minutos:
- ❌ **Necesita cambios:** corrige el archivo y **edita el issue** con el adjunto nuevo; se vuelve a comprobar.
- ✅ **Pasa las comprobaciones automáticas:** se abre un pull request y el issue lleva la etiqueta «pending review» (pendiente de revisión). **Todavía no está aprobado.**

## 4. La revisión

El responsable lee el agente, comprueba las normas de [REVIEW.md](REVIEW.md) y charla con él en Offlined con el modelo recomendado, intentando también que rompa las normas. Puede pedirte cambios en el issue. **Cuando se acepta el pull request, el agente queda aprobado** y aparece en Offlined en unos minutos.

## Qué hace bueno a un agente

- Un papel claro y un campo en el que ayude de verdad (un apicultor, un entrenador de ajedrez, un narrador de mitos…).
- Una personalidad que se note en cómo habla, sin discursos largos.
- Honesto: dice cuándo no sabe algo y no se inventa datos.
- Saludos amables que usen `{user}`.

## Normas

- Un agente por issue o pull request, solo dentro de `agents/<tu-usuario-de-github>.<slug>/`.
- Los 10 idiomas son obligatorios (vale la traducción con IA; revisa lo que puedas).
- Tienes que poder publicar el agente y su avatar con CC BY 4.0 o CC0 1.0.
- Nadie más puede cambiar tu agente: para avisar de un problema, abre un issue «Problema con un agente»; para mejorar el tuyo, envía una versión nueva (misma carpeta).

## Licencia

La eliges en el formulario: **CC BY 4.0** (se te cita por tu nombre) o **CC0 1.0** (dominio público). Las dos permiten a Offlined y a cualquiera usar, compartir y adaptar el agente y su avatar, también comercialmente.
