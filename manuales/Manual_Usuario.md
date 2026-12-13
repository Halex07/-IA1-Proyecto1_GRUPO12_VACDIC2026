# Manual de usuario

## Logic Detective: Diagnóstico y Farmacia

**Universidad de San Carlos de Guatemala** · Facultad de Ingeniería · Ingeniería en Ciencias y Sistemas
Laboratorio de Inteligencia Artificial 1 · Escuela de Vacaciones Diciembre 2026 · Grupo 12

---

## Índice

1. [Introducción](#1-introducción)
2. [Cómo ingresar](#2-cómo-ingresar)
3. [Pantalla principal](#3-pantalla-principal)
4. [Expediente del caso](#4-expediente-del-caso)
5. [Diagnóstico](#5-diagnóstico)
6. [Medicamentos](#6-medicamentos)
7. [Bitácora](#7-bitácora)
8. [Registrar un caso nuevo](#8-registrar-un-caso-nuevo)
9. [Eliminar un caso](#9-eliminar-un-caso)
10. [Tema claro y oscuro](#10-tema-claro-y-oscuro)
11. [Recorrido de ejemplo](#11-recorrido-de-ejemplo)
12. [Solución de problemas](#12-solución-de-problemas)

---

## 1. Introducción

Logic Detective es un sistema experto que analiza casos clínicos. A partir de síntomas, signos, pruebas, antecedentes y declaraciones, indica el diagnóstico más probable, detecta contradicciones y señala qué medicamentos son seguros y cuáles se descartan. El razonamiento lo realiza un motor desarrollado en Prolog.

> **Aviso:** es un sistema con fines académicos. No sustituye la valoración de un profesional de salud y no debe usarse con pacientes reales.

## 2. Cómo ingresar

**Requisitos:** un navegador actualizado (Chrome, Edge o Firefox) y conexión a internet. No hay que instalar nada ni crear una cuenta.

1. Abra el navegador.
2. Escriba la dirección **http://3.139.235.181** (con `http://`, no `https://`).

La dirección puede cambiar si el servidor se detiene y se vuelve a iniciar.

## 3. Pantalla principal

![Pantalla principal](img/01_inicio.png)

| Elemento | Función |
|---|---|
| **Indicador de estado** (arriba a la derecha) | *Motor Prolog conectado* en verde significa que el sistema está listo |
| **Botón de luna o sol** | Cambia entre tema claro y oscuro |
| **Lista Caso** | Selecciona el caso a consultar |
| **Expediente** | Datos del paciente y la información del caso |
| **Diagnóstico** | Resultado del análisis |
| **Medicamentos** | Medicamentos seguros y descartados |
| **Bitácora** | Historial de consultas del caso |
| **Nuevo caso** | Formulario para registrar un caso |

Casos de demostración incluidos:

| Caso | Motivo de consulta |
|---|---|
| Caso fiebre | Fiebre y dolor de cuerpo |
| Caso digestivo | Malestar digestivo |
| Caso respiratorio | Congestión y tos |

## 4. Expediente del caso

Elija un caso en la lista y abra la pestaña **Expediente**.

![Expediente del caso](img/02_expediente.png)

El expediente muestra:

- **Paciente:** nombre, edad, peso, embarazo y motivo de consulta.
- **Pista:** orientación para la investigación (en los casos de demostración).
- **Evidencias:** síntomas, signos y resultados de laboratorio.
- **Antecedentes:** viajes, exposiciones, contactos, evolución y enfermedades crónicas.
- **Declaraciones:** lo que dicen el paciente o un familiar.
- **Pruebas:** resultado e interpretación de cada examen.

El enlace **Ver respuesta JSON**, al final de cada pestaña, muestra los datos técnicos. No es necesario para usar el sistema.

## 5. Diagnóstico

Abra la pestaña **Diagnóstico**.

![Diagnóstico](img/03_diagnostico.png)

### 5.1 Diagnóstico más probable

Muestra la enfermedad con mayor puntaje. Si aparece **Requiere evaluacion medica**, la información no alcanza para concluir.

### 5.2 Evaluación de candidatas

Cada enfermedad muestra su puntaje y su nivel:

| Nivel | Significado |
|---|---|
| **Alto** | 9 puntos o más |
| **Medio** | De 4 a 8 puntos |
| **Bajo** | Menos de 4 puntos |
| **Descartado** | Una evidencia la excluye. Aparece tachada, con la razón |

El puntaje se calcula así:

| Coincidencia | Puntos |
|---|---:|
| Cada síntoma característico | +2 |
| Cada signo característico | +2 |
| Cada factor de riesgo | +1 |
| Prueba positiva específica | +5 |
| Criterio de exclusión | −100 |

### 5.3 Contradicciones

Indica cuando una declaración no coincide con la evidencia u otra declaración. Por ejemplo, el paciente niega tener erupción, pero la evidencia la registra.

## 6. Medicamentos

Abra la pestaña **Medicamentos**.

### 6.1 Medicamentos seguros y descartados

![Medicamentos seguros y descartados](img/05_medicamentos_seguros.png)

- **Medicamentos seguros:** indicados para el diagnóstico y sin motivos de exclusión para ese paciente.
- **Medicamentos descartados:** se muestran con la razón (alergia, contraindicación por el caso o por el paciente, o interacción con un medicamento que ya usa).

### 6.2 Referencia a un médico

![Referencia médica](img/04_medicamentos_referencia.png)

Si aparece **Requiere referencia médica**, el sistema no sugiere ningún medicamento. Ocurre cuando hay:

- un signo de alarma (por ejemplo sangrado, desmayo o dificultad respiratoria);
- sospecha de dengue con plaquetas disminuidas;
- asma con sibilancias.

## 7. Bitácora

La pestaña **Bitácora** lista las acciones registradas para el caso seleccionado, de la más reciente a la más antigua.

![Bitácora](img/06_bitacora.png)

La fecha está en hora UTC (Guatemala es UTC−6). Volver a una pestaña ya consultada, sin recargar la página, puede no generar un registro nuevo.

## 8. Registrar un caso nuevo

1. Haga clic en **Nuevo caso**.

![Formulario de caso nuevo](img/07_nuevo_caso_inicio.png)

2. Complete los datos del **Paciente**. Nombre, edad y peso son obligatorios.
3. Marque los **síntomas**, **signos** y resultados de **laboratorio**. Si un valor no está en la lista, escríbalo en **Otro…** y presione **Añadir**.
4. En **Antecedentes**, **Declaraciones** y **Resultados de pruebas**, use **Agregar fila** para incluir más de uno. El ícono de basurero quita una fila.
5. Marque **alergias**, **enfermedades crónicas** y **medicamentos que ya usa**.
6. Presione **Registrar caso**.

![Formulario completado](img/08_nuevo_caso_lleno.png)

El sistema abre el diagnóstico del caso recién creado:

![Resultado del caso nuevo](img/09_resultado_nuevo.png)

En la pestaña **Medicamentos** se ven las recomendaciones:

![Medicamentos del caso nuevo](img/10_medicamentos_nuevo.png)

### Reglas de llenado

| Campo | Regla |
|---|---|
| Nombre | De 2 a 40 caracteres, comenzando con una letra, sin repetir otro paciente |
| Edad | Número entero de 0 a 120 |
| Peso | De 1 a 400 kg |
| Otros textos | Deben comenzar con una letra: escriba *tres días* en lugar de *3 días* |

**Consejo:** mientras más evidencias registre, más preciso será el resultado. Use solo datos ficticios.

## 9. Eliminar un caso

1. Seleccione el caso y abra **Expediente**.
2. Baje hasta el final y presione **Eliminar este caso**.
3. Confirme. La acción no se puede deshacer.

![Eliminar un caso](img/11_eliminar.png)

Solo se pueden eliminar los casos registrados por usuarios. Los casos de demostración no muestran este botón.

## 10. Tema claro y oscuro

Use el botón de la esquina superior derecha. El navegador recuerda la elección.

![Tema oscuro](img/13_tema_oscuro.png)

## 11. Recorrido de ejemplo

1. Seleccione **Caso fiebre** y revise el **Expediente**.
2. Abra **Diagnóstico**: el resultado es **Dengue** y se detecta una contradicción sobre la erupción.
3. Abra **Medicamentos**: el sistema pide referir al médico y descarta el ibuprofeno.
4. Abra **Bitácora** para ver las consultas realizadas.

## 12. Solución de problemas

| Problema | Causa probable | Qué hacer |
|---|---|---|
| La página no carga | El servidor está apagado o cambió la dirección | Verifique la dirección con el equipo |
| El navegador muestra error de conexión segura | Se está usando `https://` | Escriba `http://` |
| *Sin conexión con el motor* | El motor Prolog no responde | Recargue la página; si sigue, avise al equipo |
| *No se pudo registrar: Ya existe un paciente...* | Nombre repetido | Use otro nombre o agregue un apellido |
| *debe empezar con una letra* | Un texto empieza con un número | Escriba el número con palabras |
| *debe estar entre...* | Edad o peso fuera de rango | Corrija el valor |
| No aparecen medicamentos seguros | Se requiere referencia médica o no hay uno indicado | Lea el aviso de la pestaña |
| No se ve un caso creado por otra persona | La lista se cargó antes | Recargue la página |

Ejemplo de error por nombre repetido:

![Error de nombre duplicado](img/12_error_duplicado.png)
