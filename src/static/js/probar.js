document.addEventListener("DOMContentLoaded", function () {
    var contadorPreguntas = 2;
    var contadorOpciones = 0;
    var contenedorPreguntas = document.getElementById("contenedor-preguntas");

    // Delegación de eventos para escuchar cambios en los selectores de tipo pregunta
    contenedorPreguntas.addEventListener("change", function (event) {
        var elementoSeleccionado = event.target;
        var informacionDiv = elementoSeleccionado
            .closest(".row")
            .querySelector(".contenedor-tipo-pregunta");
        var pregunta = elementoSeleccionado
            .closest(".row")
            .querySelector(".preguntas");
        var npregunta = informacionDiv.id;

        if (!informacionDiv) return; // Si no hay contenedor de información, salir

        var selectedOption = elementoSeleccionado.value;

        if (selectedOption === "abierta") {
            informacionDiv.innerHTML = htmlAbierta;
            pregunta.name = "preguntasAbiertas[]";
        } else if (selectedOption === "multiple") {
            informacionDiv.innerHTML = htmlMultiple;
            pregunta.name = "preguntasMultiples[]";
            agregarBotonAgregarOpcion(informacionDiv, 2);
        } else if (selectedOption === "casillas") {
            informacionDiv.innerHTML = htmlCasillas;
            pregunta.name = "preguntasRadio[]";
            agregarBotonAgregarOpcion(informacionDiv, 3);
        }
    });

    var htmlAbierta = `<div class="form-group abierta">
        <textarea class="form-control" rows="3" placeholder="Texto de respuesta abierta" readonly></textarea> </div>`;

    var htmlMultiple = `<div class="form-check cont-radio">
        <input class="form-check-input" type="radio" name="exampleRadios" id="exampleRadios1" value="option1" disabled>
        <label class="form-check-label" for="exampleRadios1">
            <div class="row align-items-center">
                <div class="col-5">
                    <input type="question" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options[]">
                </div>
                <div class="col-3">
                    <input type="file" class="form-control-file options_imgs" id="img1" name="img1[]" accept="image/*">
                </div>
                <div class="col-4">
                    <button type="button" id="botonAgregarOpcionR" class="btn btn-warning btn-sm botonAgOpcionR">Añadir opción</button>
                </div>
            </div>
        </label>
        </div>`;

    var htmlCasillas = `<div class="form-check multiple">
        <input class="form-check-input" type="checkbox" value="" id="defaultCheck1" disabled>
        <label class="form-check-label" for="exampleRadios1">
            <div class="row align-items-center">
                <div class="col-5">
                    <input type="question" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options1[]">
                </div>
                <div class="col-3">
                    <input type="file" class="form-control-file options_imgs" id="img1" name="img1[]" accept="image/*">
                </div>
                <div class="col-4">
                    <button type="button" id="botonAgregarOpcionM" class="btn btn-warning btn-sm botonAgOpcionM">Añadir opción</button>
                </div>
            </div>
        </label>
        </div>`;

    boton = document.getElementById("botonAgregarPregunta");
    boton.addEventListener("click", function () {
        // Crear un nuevo elemento div para la pregunta
        var nuevaPregunta = document.createElement("div");
        nuevaPregunta.className = "row cont-main";
        nuevaPregunta.innerHTML = `
        <div class="form-group col-sm-6 col-md-6">
            <label for="preguntaInput">Pregunta</label>
            <input type="question" class="form-control preguntas na" id="pregunta${contadorPreguntas}" name="preguntas[]" placeholder="Pregunta">
        </div>
        <div class="form-group col-sm-6 col-md-6">
            <label for="tipoPreguntaSelect">Tipo de pregunta</label>
            <select class="form-control tipoPreguntaSelect" id="tipoPreguntaSelect${contadorPreguntas}">
                <option disabled selected>Seleccione tipo de pregunta</option>
                <option value="abierta">Abierta</option>
                <option value="multiple">Opción múltiple</option>
                <option value="casillas">Casillas de selección</option>
            </select>
        </div>
        <div class="contenedor-tipo-pregunta" id="${contadorPreguntas}">
            <!-- Contenido adicional si es necesario -->
        </div>`;
        contadorPreguntas++;
        // Agregar el nuevo div al contenedor de preguntas
        contenedorPreguntas.appendChild(nuevaPregunta);
    });

    function agregarBotonAgregarOpcion(informacionDiv, tipoPregunta) {
        var noPregunta = informacionDiv.id;
        if (tipoPregunta == 2) {
            const addOptionButton = informacionDiv.querySelector(".botonAgOpcionR");
            if (addOptionButton) {
                addOptionButton.addEventListener("click", function () {
                    const optionInput = document.createElement("div");
                    var opcionR = `<div class="form-check cont-radio">
                    <input class="form-check-input" type="radio" name="exampleRadios" id="exampleRadios1" value="option1" disabled>
                    <label class="form-check-label" for="exampleRadios1">
                        <div class="row align-items-center">
                            <div class="col-6">
                                <input type="question" id="${contadorOpciones}" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options${noPregunta}[]">
                            </div>
                            <div class="col-3">
                                <input type="file" class="form-control-file options_imgs" id="img${contadorOpciones}" name="imgs${noPregunta}[]" accept="image/*">
                            </div>
                        </div>
                    </label>
                    </div>`;
                    optionInput.innerHTML = opcionR;
                    informacionDiv.appendChild(optionInput);
                    contadorOpciones++;
                });
            }
        } else if (tipoPregunta == 3) {
            var addOptionButton = informacionDiv.querySelector(".botonAgOpcionM");
            if (addOptionButton) {
                addOptionButton.addEventListener("click", function () {
                    const optionInput = document.createElement("div");
                    var opcionM = `<div class="form-check multiple">
                    <input class="form-check-input" type="checkbox" value="" id="defaultCheck1" disabled>
                    <label class="form-check-label" for="exampleRadios1">
                        <div class="row align-items-center">
                            <div class="col-6">
                                <input type="question" id="${contadorOpciones}" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options${noPregunta}[]">
                            </div>
                            <div class="col-3">
                                <input type="file" class="form-control-file options_imgs" id="img${contadorOpciones}" name="imgs${noPregunta}[]" accept="image/*">
                            </div>
                        </div>
                    </label>
                    </div>`;
                    optionInput.innerHTML = opcionM;
                    informacionDiv.appendChild(optionInput);
                    contadorOpciones++;
                });
            }
        } else {
            console.log("Error");
        }
    }

    // Función para recolectar las preguntas y opciones y enviarlas al servidor
    document
        .getElementById("enviarEncuesta")
        .addEventListener("click", function (event) {
            event.preventDefault();
            var preguntas = [];
            var contenedoresPreguntas = document.querySelectorAll(".row.cont-main");

            // Crear una lista de promesas para esperar a que todas las imágenes sean procesadas
            var promesas = [];

            contenedoresPreguntas.forEach(function (contenedor) {
                var preguntaText = contenedor.querySelector(".preguntas").value;
                var tipoPregunta = contenedor.querySelector(".tipoPreguntaSelect").value;
                var opciones = [];

                if (tipoPregunta === "multiple" || tipoPregunta === "casillas") {
                    var opcionesInputs = contenedor.querySelectorAll(".options");
                    var imagenesInputs = contenedor.querySelectorAll(".options_imgs");

                    opcionesInputs.forEach(function (opcionInput, index) {
                        var txt_opcion = opcionInput.value;
                        var imagenInput = imagenesInputs[index]; // Obtener el input de imagen correspondiente

                        if (imagenInput.files[0]) {
                            var reader = new FileReader();

                            // Usar una promesa para manejar la carga asíncrona de la imagen
                            var promesa = new Promise(function (resolve) {
                                reader.onload = function (e) {
                                    var base64String = e.target.result.split(',')[1]; // Extrae la parte base64
                                    resolve({ opcion: txt_opcion, imagen: base64String });
                                };
                                reader.readAsDataURL(imagenInput.files[0]);
                            });

                            // Agregar la promesa a la lista
                            promesas.push(promesa);
                        } else {
                            // Si no hay imagen, simplemente agregar la opción sin imagen
                            opciones.push({ opcion: txt_opcion, imagen: null });
                        }
                    });

                    // Esperar a que todas las promesas se resuelvan
                    Promise.all(promesas).then(function (resultados) {
                        // Añadir las opciones procesadas a la lista de opciones
                        resultados.forEach(function (resultado) {
                            opciones.push(resultado);
                        });

                        preguntas.push({
                            pregunta: preguntaText,
                            tipo: tipoPregunta,
                            opciones: opciones,
                        });

                        // Enviar los datos de la encuesta una vez que todos los datos estén listos
                        var encuesta = {
                            titulo: document.getElementById("titulo").value,
                            descripcion: document.getElementById("descripcion").value,
                            mujeres: document.getElementById("mujeres").value,
                            hombres: document.getElementById("hombres").value,
                            comunidad: document.getElementById("comunidad").value,
                            status: document.getElementById("status").value,
                            preguntas: preguntas,
                        };

                        fetch("/create_form", {
                            method: "POST",
                            headers: {
                                "Content-Type": "application/json",
                                "X-CSRFToken": document.querySelector('input[name="csrf_token"]').value,
                            },
                            body: JSON.stringify(encuesta),
                        })
                        .then((response) => response.json())
                        .then((data) => {
                            console.log(data);
                            window.location.reload();
                        })
                        .catch((error) => console.error("Error:", error));
                    });
                } else {
                    preguntas.push({
                        pregunta: preguntaText,
                        tipo: tipoPregunta,
                        opciones: opciones,
                    });
                }
            });
        });
});
