import { Question } from './Clases/Question.js';
import { Option } from './Clases/Option.js';

document.addEventListener('DOMContentLoaded', () => {
    // --- VARIABLES GLOBALES Y ELEMENTOS DEL DOM ---
    const contenedorPreguntas = document.getElementById('contenedor-preguntas');
    const botonAgregarPregunta = document.getElementById('botonAgregarPregunta');
    const globalImageInput = document.getElementById('global-image-input');
    let activeImageTarget = null; // Guardará el elemento (opción o fila) que está cargando una imagen

    // --- FUNCIONES AUXILIARES ---
    /**
     * Ajusta la altura de un textarea según su contenido.
     * @param {HTMLTextAreaElement} textarea - El textarea a ajustar.
     */
    const ajustarAlturaTextarea = (textarea) => {
        textarea.style.height = 'auto'; // Resetea la altura
        textarea.style.height = `${textarea.scrollHeight}px`; // Ajusta a la altura del contenido
    };

    /**
     * Ajusta todos los textareas de preguntas al cargar o escribir.
     */
    const ajustarTextareas = () => {
        document.querySelectorAll('.pregunta-textarea').forEach(textarea => {
            ajustarAlturaTextarea(textarea);
        });
    };

    // --- FUNCIONES PRINCIPALES ---
    /**
     * Añade una nueva tarjeta de pregunta al formulario.
     */
    const agregarPregunta = () => {
        const idPregunta = `pregunta_${Date.now()}`; // ID único para la tarjeta
        const tarjetaPreguntaHTML = `
            <div id="${idPregunta}" class="pregunta-card bg-gray-50 dark:bg-gray-700/50 rounded-xl border border-gray-200 dark:border-gray-700 p-5 mb-6 shadow-sm pregunta-card-enter">
                <!-- Cabecera de la tarjeta de pregunta -->
                <div class="flex flex-col sm:flex-row justify-between sm:items-center gap-4 mb-4 pb-4 border-b border-gray-200 dark:border-gray-600">
                    <div class="flex items-center gap-3">
                        <span class="flex-shrink-0 bg-indigo-100 dark:bg-indigo-500/20 text-indigo-600 dark:text-indigo-300 text-sm font-bold rounded-full h-8 w-8 items-center justify-center"></span>
                        <textarea name="${idPregunta}_texto" class="pregunta-textarea w-full text-lg font-semibold bg-transparent focus:outline-none" placeholder="Escribe tu pregunta aquí..." required></textarea>
                    </div>
                    <div class="flex items-center gap-2">
                        <select name="${idPregunta}_tipo" class="tipo-pregunta-select w-48 create-survey-card dark:bg-gray-700 border-gray-300 dark:border-gray-600 rounded-md shadow-sm text-sm" data-target="${idPregunta}">
                            <option value="abierta">Abierta (Texto)</option>
                            <option value="unica">Opción Única</option>
                            <option value="multiple">Opción Múltiple</option>
                            <option value="matriz_unica">Matriz (Única por fila)</option>
                            <option value="matriz_multiple">Matriz (Múltiple por fila)</option>
                        </select>
                        <button type="button" class="eliminar-pregunta text-gray-400 hover:text-red-500 dark:hover:text-red-400 p-2" data-target="${idPregunta}">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>
                        </button>
                    </div>
                </div>
                <!-- Cuerpo de la tarjeta (se rellena dinámicamente) -->
                <div class="pregunta-body"></div>
            </div>
        `;

        contenedorPreguntas.insertAdjacentHTML('beforeend', tarjetaPreguntaHTML);

        const nuevaTarjeta = document.getElementById(idPregunta);
        requestAnimationFrame(() => {
            nuevaTarjeta.classList.add('pregunta-card-enter-active');
            ajustarTextareas(); // Ajustar altura del textarea
        });

        actualizarCuerpoPregunta(nuevaTarjeta.querySelector('.tipo-pregunta-select'));
    };

    /**
     * Actualiza el cuerpo de una pregunta cuando se cambia el tipo.
     * @param {HTMLSelectElement} selectElement - El select que disparó el evento.
     */
    const actualizarCuerpoPregunta = (selectElement) => {
        const tipoSeleccionado = selectElement.value;
        const idPregunta = selectElement.dataset.target;
        const tarjetaPregunta = document.getElementById(idPregunta);
        const cuerpoPregunta = tarjetaPregunta.querySelector('.pregunta-body');

        cuerpoPregunta.innerHTML = '';

        switch (tipoSeleccionado) {
            case 'abierta':
                cuerpoPregunta.innerHTML = '<p class="text-sm text-gray-500 dark:text-gray-400 italic">Los usuarios podrán escribir una respuesta libre.</p>';
                break;
            case 'unica':
            case 'multiple':
                cuerpoPregunta.innerHTML = generarHtmlOpciones(idPregunta, tipoSeleccionado);
                break;
            case 'matriz_unica':
            case 'matriz_multiple':
                cuerpoPregunta.innerHTML = generarHtmlMatriz(idPregunta);
                break;
        }
    };

    // --- FUNCIONES GENERADORAS DE HTML ---
    const generarHtmlOpciones = (idPregunta, tipo) => {
        const inputType = tipo === 'unica' ? 'radio' : 'checkbox';
        return `
            <div class="opciones-container space-y-3"></div>
            <button type="button" class="agregar-opcion mt-3 flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-800 dark:text-indigo-400 dark:hover:text-indigo-300" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 5a1 1 0 011 1v3h3a1 1 0 110 2h-3v3a1 1 0 11-2 0v-3H6a1 1 0 110-2h3V6a1 1 0 011-1z" clip-rule="evenodd" /></svg>
                Añadir Opción
            </button>
        `;
    };

    const generarHtmlMatriz = (idPregunta) => {
        return `
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                    <h4 class="font-semibold mb-2">Filas (Opciones a evaluar)</h4>
                    <div class="filas-container space-y-2"></div>
                    <button type="button" class="agregar-fila mt-2 flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-800 dark:text-indigo-400 dark:hover:text-indigo-300" data-id-pregunta="${idPregunta}">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 5a1 1 0 011 1v3h3a1 1 0 110 2h-3v3a1 1 0 11-2 0v-3H6a1 1 0 110-2h3V6a1 1 0 011-1z" clip-rule="evenodd" /></svg>
                        Añadir Fila
                    </button>
                </div>
                <div>
                    <h4 class="font-semibold mb-2">Columnas (Escala de evaluación)</h4>
                    <div class="columnas-container space-y-2"></div>
                    <button type="button" class="agregar-columna mt-2 flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-800 dark:text-indigo-400 dark:hover:text-indigo-300" data-id-pregunta="${idPregunta}">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 5a1 1 0 011 1v3h3a1 1 0 110 2h-3v3a1 1 0 11-2 0v-3H6a1 1 0 110-2h3V6a1 1 0 011-1z" clip-rule="evenodd" /></svg>
                        Añadir Columna
                    </button>
                </div>
            </div>
            <div class="mt-6">
                <h4 class="font-semibold mb-2">Vista Previa de la Matriz</h4>
                <div class="matriz-preview overflow-x-auto"></div>
            </div>
        `;
    };

    // --- MANEJADORES DE EVENTOS (usando delegación) ---
    contenedorPreguntas.addEventListener('click', (e) => {
        const target = e.target;

        if (target.closest('.eliminar-pregunta')) {
            const boton = target.closest('.eliminar-pregunta');
            document.getElementById(boton.dataset.target)?.remove();
        }

        if (target.closest('.agregar-opcion')) {
            const boton = target.closest('.agregar-opcion');
            const { idPregunta, inputType } = boton.dataset;
            const opcionesContainer = boton.previousElementSibling;
            const numOpcion = Date.now(); // Usar timestamp para ID único

            const opcionHTML = `
                <div class="opcion-item create-survey-card dark:bg-gray-800 p-2 rounded-lg border border-gray-200 dark:border-gray-600">
                    <div class="flex items-center gap-3">
                        <input type="${inputType}" name="${idPregunta}_opciones_group" class="mt-1 h-4 w-4 text-indigo-600 border-gray-300 dark:border-gray-500 focus:ring-indigo-500" disabled>
                        <input type="text" name="${idPregunta}_opcion_${numOpcion}_texto" class="w-full bg-transparent focus:outline-none text-sm" placeholder="Texto de la opción" required>
                        <button type="button" class="add-image-btn text-gray-400 hover:text-indigo-500 p-1 rounded-md">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M4 3a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V5a2 2 0 00-2-2H4zm12 12H4l4-8 3 6 2-4 3 6z" clip-rule="evenodd" /></svg>
                        </button>
                        <button type="button" class="eliminar-opcion text-gray-400 hover:text-red-500 p-1 rounded-md">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
                        </button>
                    </div>
                    <div class="image-preview-wrapper mt-2 pl-8" style="display: none;">
                        <img src="" class="image-preview h-24 w-24 object-cover rounded-md border border-gray-200 dark:border-gray-600"/>
                        <input type="hidden" name="${idPregunta}_opcion_${numOpcion}_imagen" class="image-hidden-input">
                        <button type="button" class="remove-image-btn text-xs text-red-500 hover:underline mt-1">Quitar imagen</button>
                    </div>
                </div>
            `;
            opcionesContainer.insertAdjacentHTML('beforeend', opcionHTML);
        }

        if (target.closest('.eliminar-opcion')) {
            target.closest('.opcion-item').remove();
        }

        if (target.closest('.agregar-fila')) {
            const boton = target.closest('.agregar-fila');
            const { idPregunta } = boton.dataset;
            const filasContainer = boton.previousElementSibling;
            const numFila = Date.now();
            const filaHTML = `
                <div class="fila-item create-survey-card dark:bg-gray-800 p-2 rounded-lg border border-gray-200 dark:border-gray-600">
                    <div class="flex items-center gap-3">
                        <input type="text" name="${idPregunta}_fila_${numFila}_texto" class="w-full bg-transparent focus:outline-none text-sm" placeholder="Texto de la fila" required>
                        <button type="button" class="add-image-btn text-gray-400 hover:text-indigo-500 p-1 rounded-md">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M4 3a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V5a2 2 0 00-2-2H4zm12 12H4l4-8 3 6 2-4 3 6z" clip-rule="evenodd" /></svg>
                        </button>
                        <button type="button" class="eliminar-fila-columna text-gray-400 hover:text-red-500 p-1 rounded-md">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
                        </button>
                    </div>
                    <div class="image-preview-wrapper mt-2" style="display: none;">
                        <img src="" class="image-preview h-24 w-24 object-cover rounded-md border border-gray-200 dark:border-gray-600"/>
                        <input type="hidden" name="${idPregunta}_fila_${numFila}_imagen" class="image-hidden-input">
                        <button type="button" class="remove-image-btn text-xs text-red-500 hover:underline mt-1">Quitar imagen</button>
                    </div>
                </div>
            `;
            filasContainer.insertAdjacentHTML('beforeend', filaHTML);
            actualizarPreviewMatriz(boton.closest('.pregunta-card'));
        }

        if (target.closest('.agregar-columna')) {
            const boton = target.closest('.agregar-columna');
            const { idPregunta } = boton.dataset;
            const columnasContainer = boton.previousElementSibling;
            const numColumna = Date.now();
            const columnaHTML = `
                <div class="flex items-center gap-2">
                    <input type="text" name="${idPregunta}_columna_${numColumna}" class="w-full create-survey-card dark:bg-gray-800 border-gray-300 dark:border-gray-600 rounded-md shadow-sm text-sm p-2" placeholder="Texto de la columna" required>
                    <button type="button" class="eliminar-fila-columna text-gray-400 hover:text-red-500 p-1">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
                    </button>
                </div>
            `;
            columnasContainer.insertAdjacentHTML('beforeend', columnaHTML);
            actualizarPreviewMatriz(boton.closest('.pregunta-card'));
        }

        if (target.closest('.eliminar-fila-columna')) {
            const tarjeta = target.closest('.pregunta-card');
            const filaItem = target.closest('.fila-item');
            if (filaItem) {
                filaItem.remove();
            } else {
                target.closest('.flex').remove();
            }
            actualizarPreviewMatriz(tarjeta);
        }

        if (target.closest('.add-image-btn')) {
            activeImageTarget = target.closest('.opcion-item, .fila-item');
            globalImageInput.click();
        }

        if (target.closest('.remove-image-btn')) {
            const item = target.closest('.opcion-item, .fila-item');
            const previewWrapper = item.querySelector('.image-preview-wrapper');
            const previewImg = item.querySelector('.image-preview');
            const hiddenInput = item.querySelector('.image-hidden-input');

            previewWrapper.style.display = 'none';
            previewImg.setAttribute('src', '');
            hiddenInput.value = '';
        }
    });

    contenedorPreguntas.addEventListener('change', (e) => {
        if (e.target.classList.contains('tipo-pregunta-select')) {
            actualizarCuerpoPregunta(e.target);
        }
    });

    contenedorPreguntas.addEventListener('input', (e) => {
        if (e.target.classList.contains('pregunta-textarea')) {
            ajustarAlturaTextarea(e.target);
        }
        if (e.target.closest('.pregunta-card')?.querySelector('.matriz-preview')) {
            actualizarPreviewMatriz(e.target.closest('.pregunta-card'));
        }
    });

    globalImageInput.addEventListener('change', (e) => {
        if (!activeImageTarget || !e.target.files || e.target.files.length === 0) return;

        const file = e.target.files[0];
        const reader = new FileReader();

        reader.onload = () => {
            const previewWrapper = activeImageTarget.querySelector('.image-preview-wrapper');
            const previewImg = activeImageTarget.querySelector('.image-preview');
            const hiddenInput = activeImageTarget.querySelector('.image-hidden-input');

            previewImg.setAttribute('src', reader.result);
            hiddenInput.value = reader.result; // Guarda la imagen en base64
            previewWrapper.style.display = 'block';

            activeImageTarget = null; // Resetea el objetivo
        };

        reader.readAsDataURL(file);
        e.target.value = ''; // Permite volver a seleccionar el mismo archivo
    });

    /**
     * Actualiza la tabla de vista previa de la matriz.
     * @param {HTMLElement} tarjetaPregunta - La tarjeta de la pregunta de matriz.
     */
    const actualizarPreviewMatriz = (tarjetaPregunta) => {
        const previewContainer = tarjetaPregunta.querySelector('.matriz-preview');
        if (!previewContainer) return;

        const filasInputs = Array.from(tarjetaPregunta.querySelectorAll('.filas-container input[type="text"]'));
        const columnasInputs = Array.from(tarjetaPregunta.querySelectorAll('.columnas-container input[type="text"]'));
        const tipo = tarjetaPregunta.querySelector('.tipo-pregunta-select').value;
        const inputType = tipo === 'matriz_unica' ? 'radio' : 'checkbox';
        const idPregunta = tarjetaPregunta.id;

        if (filasInputs.length === 0 || columnasInputs.length === 0) {
            previewContainer.innerHTML = '<p class="text-sm text-center text-gray-500 dark:text-gray-400 italic">Añade al menos una fila y una columna para ver la vista previa.</p>';
            return;
        }

        let tableHTML = '<table class="w-full text-sm text-left text-gray-500 dark:text-gray-400 border-collapse">';
        tableHTML += '<thead class="text-xs text-gray-700 uppercase create-survey-container dark:bg-gray-700 dark:text-gray-300"><tr><th scope="col" class="p-3"></th>';
        columnasInputs.forEach(input => {
            tableHTML += `<th scope="col" class="p-3 text-center">${input.value || '...'}</th>`;
        });
        tableHTML += '</tr></thead>';

        tableHTML += '<tbody>';
        filasInputs.forEach((filaInput, filaIndex) => {
            tableHTML += `<tr class="create-survey-card dark:bg-gray-800 border-b dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-600"><th scope="row" class="p-3 font-medium text-gray-900 dark:text-white whitespace-nowrap">${filaInput.value || '...'}</th>`;
            columnasInputs.forEach((columnaInput, colIndex) => {
                const radioName = `${idPregunta}_fila_${filaIndex}`;
                tableHTML += `<td class="p-3 text-center"><input type="${inputType}" name="${radioName}" class="h-4 w-4 text-indigo-600 border-gray-300 dark:border-gray-600 dark:bg-gray-700 focus:ring-indigo-500" disabled></td>`;
            });
            tableHTML += '</tr>';
        });
        tableHTML += '</tbody></table>';

        previewContainer.innerHTML = tableHTML;
    };

    // --- FUNCIÓN PARA RECOPILAR DATOS Y CREAR LAS PREGUNTAS ---
    const crearEncuesta = () => {
        const preguntas = [];
        const tarjetasPreguntas = document.querySelectorAll('.pregunta-card');

        tarjetasPreguntas.forEach(tarjeta => {
            const idPregunta = tarjeta.id;
            const textoPregunta = tarjeta.querySelector(`[name="${idPregunta}_texto"]`).value;
            const tipoPregunta = tarjeta.querySelector('.tipo-pregunta-select').value;

            const opciones = [];
            const subOpciones = [];

            if (tipoPregunta === 'unica' || tipoPregunta === 'multiple') {
                const opcionesDOM = tarjeta.querySelectorAll('.opcion-item');
                opcionesDOM.forEach(opcion => {
                    const texto = opcion.querySelector('input[type="text"]').value;
                    const imagenInput = opcion.querySelector('.image-hidden-input');
                    const imagen = imagenInput ? imagenInput.value : 0;

                    opciones.push({
                        id: `opcion_${Date.now()}`,
                        text_opcion: texto,
                        imagen: imagen
                    });
                });
            } else if (tipoPregunta.includes('matriz')) {
                const filas = tarjeta.querySelectorAll('.fila-item');
                filas.forEach(fila => {
                    const texto = fila.querySelector('input[type="text"]').value;
                    const imagenInput = fila.querySelector('.image-hidden-input');
                    const imagen = imagenInput ? imagenInput.value : 0;

                    opciones.push({
                        id: `fila_${Date.now()}`,
                        text_opcion: texto,
                        imagen: imagen
                    });
                });

                const columnas = tarjeta.querySelectorAll('.columnas-container input[type="text"]');
                columnas.forEach(columna => {
                    const texto = columna.value;
                    subOpciones.push({
                        id: `columna_${Date.now()}`,
                        text_opcion: texto
                    });
                });
            }

            preguntas.push({
                _id: idPregunta,
                _question: textoPregunta,
                _type: tipoPregunta,
                _options: opciones,
                _subOptions: subOpciones
            });
        });

        return preguntas;
    };

    // --- MANEJADOR DE ENVÍO DEL FORMULARIO ---
    document.getElementById('formEncuesta').addEventListener('submit', async function (e) {
        e.preventDefault();

        const submitBtn = this.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerText = "Enviando..."; // Feedback visual
        }

        const encuestaData = {
            titulo: document.getElementById('titulo').value,
            descripcion: document.getElementById('descripcion').value,
            comunidad: document.getElementById('comunidad').value,
            status: document.getElementById('status').value,
            preguntas: crearEncuesta()
        };

        try {
            const response = await fetch('/create_form', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': document.querySelector('[name=csrf_token]')?.value || ''
                },
                body: JSON.stringify(encuestaData)
            });

            const result = await response.json();

            if (result.redirect) {
                window.location.href = result.redirect;
            } else {
                alert(result.message || 'Encuesta creada');
                if (submitBtn) {
                    submitBtn.disabled = false;
                    submitBtn.innerText = "Crear Encuesta"; // Restaurar texto
                }
            }
        } catch (error) {
            console.error('Error al enviar la encuesta:', error);
            alert('Ocurrió un error al crear la encuesta');
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerText = "Crear Encuesta";
            }
        }
    });

    // --- INICIALIZACIÓN ---
    botonAgregarPregunta.addEventListener('click', agregarPregunta);

    // Añadir la primera pregunta al cargar la página
    agregarPregunta();
    ajustarTextareas(); // Ajustar textareas al cargar
});