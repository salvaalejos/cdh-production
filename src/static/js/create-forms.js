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

        if (!informacionDiv) return; // Si no hay contenedor de información, salir

        var selectedOption = elementoSeleccionado.value;

        if (selectedOption === "abierta") {
            informacionDiv.innerHTML = htmlAbierta;
            pregunta.name = "preguntasAbiertas[]";
        } else if (selectedOption === "multiple") {
            informacionDiv.innerHTML = htmlMultiple;
            pregunta.name = "preguntasRadio[]"; // Cambio aquí
            agregarBotonAgregarOpcion(informacionDiv, 3); // Cambio aquí
        } else if (selectedOption === "casillas") {
            informacionDiv.innerHTML = htmlCasillas;
            pregunta.name = "preguntasMultiples[]"; // Cambio aquí
            agregarBotonAgregarOpcion(informacionDiv, 2); // Cambio aquí
        }
        
    });

    var htmlAbierta = `<div class="form-group abierta">
        <textarea class="form-control" rows="3" placeholder="Texto de respuesta abierta" readonly></textarea> </div>`;

    var htmlMultiple = `<div class="form-check cont-radio">
        <input class="form-check-input" type="radio" name="exampleRadios" id="exampleRadios1" value="option1" disabled>
        <label class="form-check-label" for="exampleRadios1">
            <div class="row align-items-center">
                <div class="col-7">
                    <input type="question" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options[]">
                </div>
                <div class="col-4">
                    <input type="file" class="form-control-file options_imgs form-control" id="img1" name="img1[]" accept="image/*">
                </div>
                <div class="col-1">
                    <button type="button" id="botonAgregarOpcionR" class="btn btn-warning btn-sm botonAgOpcionR">
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-plus" viewBox="0 0 16 16">
                            <path d="M8 4a.5.5 0 0 1 .5.5v3h3a.5.5 0 0 1 0 1h-3v3a.5.5 0 0 1-1 0v-3h-3a.5.5 0 0 1 0-1h3v-3A.5.5 0 0 1 8 4"/>
                        </svg>
                    </button>
                </div>
            </div>
        </label>
        </div>`;

    var htmlCasillas = `<div class="form-check multiple">
        <input class="form-check-input" type="checkbox" value="" id="defaultCheck1" disabled>
        <label class="form-check-label" for="exampleRadios1">
            <div class="row align-items-center">
                <div class="col-7">
                    <input type="question" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options1[]">
                </div>
                <div class="col-4">
                    <input type="file" class="form-control-file options_imgs form-control" id="img1" name="img1[]" accept="image/*">
                </div>
                <div class="col-1">
                    <button type="button" id="botonAgregarOpcionM" class="btn btn-warning btn-sm botonAgOpcionM">
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-plus" viewBox="0 0 16 16">
                            <path d="M8 4a.5.5 0 0 1 .5.5v3h3a.5.5 0 0 1 0 1h-3v3a.5.5 0 0 1-1 0v-3h-3a.5.5 0 0 1 0-1h3v-3A.5.5 0 0 1 8 4"/>
                        </svg>
                    </button>
                </div>
            </div>
        </label>
        </div>`;

    boton = document.getElementById("botonAgregarPregunta");
    boton.addEventListener("click", function () {
        // Crear un nuevo elemento div para la pregunta
        var nuevaPregunta = document.createElement("div");
        nuevaPregunta.className = "row cont-main";
        nuevaPregunta.id = `contenedorPregunta${contadorPreguntas}`;
        nuevaPregunta.innerHTML = `
        <div class="form-group col-sm-5 col-md-5">
            <label for="pregunta${contadorPreguntas}">Pregunta</label>
            <input type="question" class="form-control preguntas na" id="pregunta${contadorPreguntas}" name="preguntas[]" placeholder="Pregunta">
        </div>
        <div class="form-group col-sm-5 col-md-5">
            <label for="tipoPreguntaSelect${contadorPreguntas}">Tipo de pregunta</label>
            <select class="form-control tipoPreguntaSelect" id="tipoPreguntaSelect${contadorPreguntas}">
                <option disabled selected>Seleccione tipo de pregunta</option>
                <option value="abierta">Abierta</option>
                <option value="multiple">Unica</option>
                <option value="casillas">Multiple</option>
            </select>
        </div>
        <div class="form-group col-sm-2 col-md-2 cont_button_delete">
            <button class="btn btn-sm btn-outline-danger btns_deleteQ" id="buttonDeleteQ${contadorPreguntas}">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-x-lg" viewBox="0 0 16 16">
                    <path d="M2.146 2.854a.5.5 0 1 1 .708-.708L8 7.293l5.146-5.147a.5.5 0 0 1 .708.708L8.707 8l5.147 5.146a.5.5 0 0 1-.708.708L8 8.707l-5.146 5.147a.5.5 0 0 1-.708-.708L7.293 8z"/>
                </svg>
            </button>
        </div>
        <div class="contenedor-tipo-pregunta row" id="${contadorPreguntas}">
            <!-- Contenido adicional si es necesario -->
        </div>`;
        contadorPreguntas++;
        // Agregar el nuevo div al contenedor de preguntas
        contenedorPreguntas.appendChild(nuevaPregunta);
    });

    // Delegación de eventos para manejar la eliminación de preguntas
    contenedorPreguntas.addEventListener("click", function (event) {
        if (event.target.closest(".btns_deleteQ")) {
            var preguntaAEliminar = event.target.closest(".row.cont-main");
            contenedorPreguntas.removeChild(preguntaAEliminar);
        }
    })

    function agregarBotonAgregarOpcion(informacionDiv, tipoPregunta) {
        var noPregunta = informacionDiv.id;
        if (tipoPregunta == 3) {
            const addOptionButton = informacionDiv.querySelector(".botonAgOpcionR");
            if (addOptionButton) {
                addOptionButton.addEventListener("click", function () {
                    const optionInput = document.createElement("div");
                    var opcionR = `<div class="form-check cont-radio row">
                    <input class="form-check-input" type="radio" name="exampleRadios" id="exampleRadios1" value="option1" disabled>
                    <label class="form-check-label" for="exampleRadios1">
                        <div class="row align-items-center">
                            <div class="col-5">
                                <input type="question" id="${contadorOpciones}" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options${noPregunta}[]">
                            </div>
                            <div class="col-5">
                                <input type="file" class="form-control-file options_imgs form-control" id="img${contadorOpciones}" name="imgs${noPregunta}[]" accept="image/*">
                            </div>
                        </div>
                    </label>
                    </div>`;
                    optionInput.innerHTML = opcionR;
                    informacionDiv.appendChild(optionInput);
                    contadorOpciones++;
                });
            }
        } else if (tipoPregunta == 2) {
            var addOptionButton = informacionDiv.querySelector(".botonAgOpcionM");
            if (addOptionButton) {
                addOptionButton.addEventListener("click", function () {
                    const optionInput = document.createElement("div");
                    var opcionM = `<div class="form-check multiple row">
                    <input class="form-check-input" type="checkbox" value="" id="defaultCheck1" disabled>
                    <label class="form-check-label" for="exampleRadios1">
                        <div class="row align-items-center">
                            <div class="col-5">
                                <input type="question" id="${contadorOpciones}" class="form-control form-control-lg options" placeholder="Ingrese una opción" name="options${noPregunta}[]">
                            </div>
                            <div class="col-5 cont_input_imgs">
                                <input type="file" class="form-control-file options_imgs form-control" id="img${contadorOpciones}" name="imgs${noPregunta}[]" accept="image/*">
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
    document.getElementById("enviarEncuesta").addEventListener("click", function (event) {
        event.preventDefault();
        var preguntas = [];
        var contenedoresPreguntas = document.querySelectorAll(".row.cont-main");
        
        var promesas = [];
    
        contenedoresPreguntas.forEach(function (contenedor) {
            var preguntaText = contenedor.querySelector(".preguntas").value;
            var tipoPregunta = contenedor.querySelector(".tipoPreguntaSelect").value;
            var opciones = [];
    
            if (tipoPregunta === "multiple" || tipoPregunta === "casillas") {
                var opcionesInputs = contenedor.querySelectorAll(".options");
                var imagenesInputs = contenedor.querySelectorAll(".options_imgs");
    
                opcionesInputs.forEach(function (opcionInput, index) {
                    var opcion = opcionInput.value;
                    var imagenInput = imagenesInputs[index];
    
                    if (imagenInput.files[0]) {
                        var reader = new FileReader();
                        var promesa = new Promise(function (resolve) {
                            reader.onload = function (e) {
                                var base64String = e.target.result.split(',')[1];
                                resolve({ opcion: opcion, imagen: base64String });
                            };
                            reader.readAsDataURL(imagenInput.files[0]);
                        });
                        promesas.push(promesa.then(function (resultado) {
                            opciones.push(resultado);
                        }));
                    } else {
                        opciones.push({ opcion: opcion, imagen: null });
                    }
                });
    
                preguntas.push({
                    pregunta: preguntaText,
                    tipo: tipoPregunta,
                    opciones: opciones,
                });
            } else {
                preguntas.push({
                    pregunta: preguntaText,
                    tipo: tipoPregunta,
                    opciones: [],
                });
            }
        });
    
        Promise.all(promesas).then(function () {
            var encuesta = {
                titulo: document.getElementById("titulo").value,
                descripcion: document.getElementById("descripcion").value,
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
    });
    
    
});
