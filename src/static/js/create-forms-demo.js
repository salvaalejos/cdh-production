import { Question } from './Clases/Question.js';
import { Option } from './Clases/Option.js';

document.addEventListener('DOMContentLoaded', () => {
    // --- VARIABLES GLOBALES Y ELEMENTOS DEL DOM ---
    const contenedorPreguntas = document.getElementById('contenedor-preguntas');
    const botonAgregarPregunta = document.getElementById('botonAgregarPregunta');
    const globalImageInput = document.getElementById('global-image-input');
    let activeImageTarget = null; // Guardará el elemento (opción o fila) que está cargando una imagen

    // --- ESCALAS PREDEFINIDAS ---
    const ESCALAS_PREDEFINIDAS = {
        'likert5': {
            label: 'Likert 5 puntos',
            opciones: ['Totalmente en desacuerdo', 'En desacuerdo', 'Neutral', 'De acuerdo', 'Totalmente de acuerdo']
        },
        'likert7': {
            label: 'Likert 7 puntos',
            opciones: ['Totalmente en desacuerdo', 'Muy en desacuerdo', 'En desacuerdo', 'Neutral', 'De acuerdo', 'Muy de acuerdo', 'Totalmente de acuerdo']
        },
        'si_no': {
            label: 'Sí / No',
            opciones: ['Sí', 'No']
        },
        'frecuencia': {
            label: 'Frecuencia',
            opciones: ['Nunca', 'Raramente', 'A veces', 'Frecuentemente', 'Siempre']
        },
        'satisfaccion': {
            label: 'Satisfacción',
            opciones: ['Muy insatisfecho', 'Insatisfecho', 'Neutral', 'Satisfecho', 'Muy satisfecho']
        },
        'numerico': {
            label: 'Escala numérica (1 a N)',
            opciones: null // Se genera dinámicamente
        }
    };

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

    // --- INICIALIZAR SORTABLE (DRAG & DROP) ---
    let sortableInstance = null;
    const initSortable = () => {
        if (typeof Sortable !== 'undefined' && contenedorPreguntas) {
            sortableInstance = Sortable.create(contenedorPreguntas, {
                animation: 200,
                handle: '.drag-handle',
                ghostClass: 'sortable-ghost',
                chosenClass: 'sortable-chosen',
                dragClass: 'sortable-drag',
                onEnd: () => {
                    actualizarNumeracion();
                }
            });
        }
    };

    /**
     * Actualiza la numeración visual de las preguntas después de reordenar
     */
    const actualizarNumeracion = () => {
        const tarjetas = document.querySelectorAll('.pregunta-card');
        tarjetas.forEach((tarjeta, idx) => {
            const badge = tarjeta.querySelector('.pregunta-badge');
            if (badge) badge.textContent = idx + 1;
        });
    };

    // --- FUNCIONES PRINCIPALES ---
    /**
     * Añade una nueva tarjeta de pregunta al formulario.
     */
    const agregarPregunta = (textoPrecargado = '', tipoPrecargado = 'abierta') => {
        const idPregunta = `pregunta_${Date.now()}`; // ID único para la tarjeta
        const contadorActual = document.querySelectorAll('.pregunta-card').length + 1;
        const tarjetaPreguntaHTML = `
            <div id="${idPregunta}" class="pregunta-card bg-gray-50 dark:bg-gray-700/50 rounded-xl border border-gray-200 dark:border-gray-700 p-5 mb-6 shadow-sm pregunta-card-enter">
                <!-- Barra superior: drag handle, badge, tipo y eliminar -->
                <div style="display:flex; align-items:center; gap:6px; margin-bottom:10px;">
                    <button type="button" class="drag-handle" style="flex-shrink:0; cursor:grab; color:#9ca3af; padding:0; border:none; background:none;" title="Arrastrar para reordenar">
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 20 20" fill="currentColor">
                            <path d="M7 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM13 2a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM7 8a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM13 8a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM7 14a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM13 14a2 2 0 1 0 0 4 2 2 0 0 0 0-4z"/>
                        </svg>
                    </button>
                    <span class="pregunta-badge" style="flex-shrink:0; background:rgba(99,102,241,0.2); color:#a5b4fc; font-size:11px; font-weight:700; border-radius:50%; width:22px; height:22px; display:inline-flex; align-items:center; justify-content:center;">${contadorActual}</span>
                    <div style="margin-left:auto; display:flex; align-items:center; gap:6px;">
                        <select name="${idPregunta}_tipo" class="tipo-pregunta-select create-survey-card" style="width:auto; min-width:180px; border:1px solid #4b5563; border-radius:6px; font-size:13px; padding:4px 8px;" data-target="${idPregunta}">
                            <option value="abierta" ${tipoPrecargado === 'abierta' ? 'selected' : ''}>Abierta (Texto)</option>
                            <option value="unica" ${tipoPrecargado === 'unica' ? 'selected' : ''}>Opción Única</option>
                            <option value="multiple" ${tipoPrecargado === 'multiple' ? 'selected' : ''}>Opción Múltiple</option>
                            <option value="matriz_unica" ${tipoPrecargado === 'matriz_unica' ? 'selected' : ''}>Matriz (Única por fila)</option>
                            <option value="matriz_multiple" ${tipoPrecargado === 'matriz_multiple' ? 'selected' : ''}>Matriz (Múltiple por fila)</option>
                        </select>
                        <button type="button" class="eliminar-pregunta" style="color:#9ca3af; background:none; border:none; padding:4px; cursor:pointer;" data-target="${idPregunta}">
                            <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>
                        </button>
                    </div>
                </div>
                <!-- Textarea de la pregunta (ancho completo) -->
                <div style="margin-bottom:16px; padding-bottom:16px; border-bottom:1px solid #374151;">
                    <textarea name="${idPregunta}_texto" class="pregunta-textarea" style="width:100%; font-size:1.1rem; font-weight:600; background:transparent; color:#e5e7eb; border:none; outline:none; resize:none; overflow:hidden;" placeholder="Escribe tu pregunta aquí..." required>${textoPrecargado}</textarea>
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
        return idPregunta;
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
            <div class="flex flex-wrap items-center gap-2 mt-3">
                <button type="button" class="agregar-opcion flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-800 dark:text-indigo-400 dark:hover:text-indigo-300" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 5a1 1 0 011 1v3h3a1 1 0 110 2h-3v3a1 1 0 11-2 0v-3H6a1 1 0 110-2h3V6a1 1 0 011-1z" clip-rule="evenodd" /></svg>
                    Añadir Opción
                </button>
                <span class="text-gray-400 dark:text-gray-500">|</span>
                <div class="opciones-rapidas-container relative">
                    <button type="button" class="btn-opciones-rapidas flex items-center gap-1 text-sm font-medium text-emerald-600 hover:text-emerald-800 dark:text-emerald-400 dark:hover:text-emerald-300" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clip-rule="evenodd" /></svg>
                        Opciones rápidas
                    </button>
                    <div class="opciones-rapidas-menu hidden absolute z-50 bottom-full mb-1 w-56 rounded-lg shadow-lg border border-gray-600 bg-gray-800 py-1">
                        <button type="button" class="escala-rapida block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="likert5" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">Likert 5 puntos</button>
                        <button type="button" class="escala-rapida block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="likert7" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">Likert 7 puntos</button>
                        <button type="button" class="escala-rapida block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="si_no" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">Sí / No</button>
                        <button type="button" class="escala-rapida block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="frecuencia" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">Frecuencia</button>
                        <button type="button" class="escala-rapida block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="satisfaccion" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">Satisfacción</button>
                        <div class="border-t border-gray-600 my-1"></div>
                        <div class="px-4 py-2">
                            <label class="text-xs text-gray-400 block mb-1">Escala numérica (1 a N):</label>
                            <div class="flex gap-2">
                                <input type="number" min="2" max="20" value="5" class="escala-num-input w-16 px-2 py-1 rounded bg-gray-700 text-gray-200 text-sm border border-gray-600" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">
                                <button type="button" class="escala-rapida-num text-sm font-medium text-emerald-400 hover:text-emerald-300" data-id-pregunta="${idPregunta}" data-input-type="${inputType}">Generar</button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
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
                    <div class="flex flex-wrap items-center gap-2 mt-2">
                        <button type="button" class="agregar-columna flex items-center gap-1 text-sm font-medium text-indigo-600 hover:text-indigo-800 dark:text-indigo-400 dark:hover:text-indigo-300" data-id-pregunta="${idPregunta}">
                            <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 5a1 1 0 011 1v3h3a1 1 0 110 2h-3v3a1 1 0 11-2 0v-3H6a1 1 0 110-2h3V6a1 1 0 011-1z" clip-rule="evenodd" /></svg>
                            Añadir Columna
                        </button>
                        <span class="text-gray-400 dark:text-gray-500">|</span>
                        <div class="opciones-rapidas-container relative">
                            <button type="button" class="btn-opciones-rapidas-cols flex items-center gap-1 text-sm font-medium text-emerald-600 hover:text-emerald-800 dark:text-emerald-400 dark:hover:text-emerald-300" data-id-pregunta="${idPregunta}">
                                <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M11.3 1.046A1 1 0 0112 2v5h4a1 1 0 01.82 1.573l-7 10A1 1 0 018 18v-5H4a1 1 0 01-.82-1.573l7-10a1 1 0 011.12-.38z" clip-rule="evenodd" /></svg>
                                Columnas rápidas
                            </button>
                            <div class="opciones-rapidas-menu-cols hidden absolute z-50 bottom-full mb-1 w-56 rounded-lg shadow-lg border border-gray-600 bg-gray-800 py-1">
                                <button type="button" class="escala-rapida-col block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="likert5" data-id-pregunta="${idPregunta}">Likert 5 puntos</button>
                                <button type="button" class="escala-rapida-col block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="likert7" data-id-pregunta="${idPregunta}">Likert 7 puntos</button>
                                <button type="button" class="escala-rapida-col block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="satisfaccion" data-id-pregunta="${idPregunta}">Satisfacción</button>
                                <button type="button" class="escala-rapida-col block w-full text-left px-4 py-2 text-sm text-gray-200 hover:bg-gray-700" data-escala="frecuencia" data-id-pregunta="${idPregunta}">Frecuencia</button>
                                <div class="border-t border-gray-600 my-1"></div>
                                <div class="px-4 py-2">
                                    <label class="text-xs text-gray-400 block mb-1">Escala numérica (1 a N):</label>
                                    <div class="flex gap-2">
                                        <input type="number" min="2" max="20" value="5" class="escala-num-input-col w-16 px-2 py-1 rounded bg-gray-700 text-gray-200 text-sm border border-gray-600" data-id-pregunta="${idPregunta}">
                                        <button type="button" class="escala-rapida-num-col text-sm font-medium text-emerald-400 hover:text-emerald-300" data-id-pregunta="${idPregunta}">Generar</button>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="mt-6">
                <h4 class="font-semibold mb-2">Vista Previa de la Matriz</h4>
                <div class="matriz-preview overflow-x-auto"></div>
            </div>
        `;
    };

    /**
     * Agrega una opción a un contenedor de opciones
     */
    const agregarOpcionAContenedor = (opcionesContainer, idPregunta, inputType, textoPrec = '', imagenPrec = '') => {
        const numOpcion = Date.now();
        const opcionHTML = `
            <div class="opcion-item create-survey-card dark:bg-gray-800 p-2 rounded-lg border border-gray-200 dark:border-gray-600">
                <div class="flex items-center gap-3">
                    <input type="${inputType}" name="${idPregunta}_opciones_group" class="mt-1 h-4 w-4 text-indigo-600 border-gray-300 dark:border-gray-500 focus:ring-indigo-500" disabled>
                    <input type="text" name="${idPregunta}_opcion_${numOpcion}_texto" class="w-full bg-transparent focus:outline-none text-sm" placeholder="Texto de la opción" value="${textoPrec}" required>
                    <button type="button" class="add-image-btn text-gray-400 hover:text-indigo-500 p-1 rounded-md">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M4 3a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V5a2 2 0 00-2-2H4zm12 12H4l4-8 3 6 2-4 3 6z" clip-rule="evenodd" /></svg>
                    </button>
                    <button type="button" class="eliminar-opcion text-gray-400 hover:text-red-500 p-1 rounded-md">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
                    </button>
                </div>
                <div class="image-preview-wrapper mt-2 pl-8" style="display: ${imagenPrec ? 'block' : 'none'};">
                    <img src="${imagenPrec || ''}" class="image-preview h-24 w-24 object-cover rounded-md border border-gray-200 dark:border-gray-600"/>
                    <input type="hidden" name="${idPregunta}_opcion_${numOpcion}_imagen" class="image-hidden-input" value="${imagenPrec || ''}">
                    <button type="button" class="remove-image-btn text-xs text-red-500 hover:underline mt-1">Quitar imagen</button>
                </div>
            </div>
        `;
        opcionesContainer.insertAdjacentHTML('beforeend', opcionHTML);
    };

    /**
     * Aplica escala rápida para opciones (única/múltiple)
     */
    const aplicarEscalaRapida = (idPregunta, inputType, opciones) => {
        const tarjeta = document.getElementById(idPregunta);
        const opcionesContainer = tarjeta.querySelector('.opciones-container');
        if (!opcionesContainer) return;
        // Limpiar opciones existentes
        opcionesContainer.innerHTML = '';
        opciones.forEach(texto => {
            agregarOpcionAContenedor(opcionesContainer, idPregunta, inputType, texto);
        });
    };

    /**
     * Aplica escala rápida para columnas de matriz
     */
    const aplicarEscalaRapidaCols = (idPregunta, opciones) => {
        const tarjeta = document.getElementById(idPregunta);
        const columnasContainer = tarjeta.querySelector('.columnas-container');
        if (!columnasContainer) return;
        columnasContainer.innerHTML = '';
        opciones.forEach(texto => {
            const numColumna = Date.now() + Math.random();
            const columnaHTML = `
                <div class="flex items-center gap-2">
                    <input type="text" name="${idPregunta}_columna_${numColumna}" class="w-full create-survey-card dark:bg-gray-800 border-gray-300 dark:border-gray-600 rounded-md shadow-sm text-sm p-2" placeholder="Texto de la columna" value="${texto}" required>
                    <button type="button" class="eliminar-fila-columna text-gray-400 hover:text-red-500 p-1">
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
                    </button>
                </div>
            `;
            columnasContainer.insertAdjacentHTML('beforeend', columnaHTML);
        });
        actualizarPreviewMatriz(tarjeta);
    };

    // --- MANEJADORES DE EVENTOS (usando delegación) ---
    contenedorPreguntas.addEventListener('click', (e) => {
        const target = e.target;

        if (target.closest('.eliminar-pregunta')) {
            const boton = target.closest('.eliminar-pregunta');
            document.getElementById(boton.dataset.target)?.remove();
            actualizarNumeracion();
        }

        if (target.closest('.agregar-opcion')) {
            const boton = target.closest('.agregar-opcion');
            const { idPregunta, inputType } = boton.dataset;
            const tarjeta = document.getElementById(idPregunta);
            const opcionesContainer = tarjeta.querySelector('.opciones-container');
            agregarOpcionAContenedor(opcionesContainer, idPregunta, inputType);
        }

        if (target.closest('.eliminar-opcion')) {
            target.closest('.opcion-item').remove();
        }

        // --- Opciones rápidas (toggle menú) ---
        if (target.closest('.btn-opciones-rapidas')) {
            e.stopPropagation();
            const menu = target.closest('.opciones-rapidas-container').querySelector('.opciones-rapidas-menu');
            // Cerrar otros menús abiertos
            document.querySelectorAll('.opciones-rapidas-menu, .opciones-rapidas-menu-cols').forEach(m => {
                if (m !== menu) m.classList.add('hidden');
            });
            menu.classList.toggle('hidden');
        }

        if (target.closest('.btn-opciones-rapidas-cols')) {
            e.stopPropagation();
            const menu = target.closest('.opciones-rapidas-container').querySelector('.opciones-rapidas-menu-cols');
            document.querySelectorAll('.opciones-rapidas-menu, .opciones-rapidas-menu-cols').forEach(m => {
                if (m !== menu) m.classList.add('hidden');
            });
            menu.classList.toggle('hidden');
        }

        // --- Aplicar escala rápida para opciones ---
        if (target.closest('.escala-rapida')) {
            const btn = target.closest('.escala-rapida');
            const escala = ESCALAS_PREDEFINIDAS[btn.dataset.escala];
            if (escala && escala.opciones) {
                aplicarEscalaRapida(btn.dataset.idPregunta, btn.dataset.inputType, escala.opciones);
            }
            btn.closest('.opciones-rapidas-menu').classList.add('hidden');
        }

        // --- Escala numérica para opciones ---
        if (target.closest('.escala-rapida-num')) {
            const btn = target.closest('.escala-rapida-num');
            const input = btn.parentElement.querySelector('.escala-num-input');
            const n = parseInt(input.value) || 5;
            const opciones = [];
            for (let i = 1; i <= Math.min(n, 20); i++) opciones.push(String(i));
            aplicarEscalaRapida(btn.dataset.idPregunta, btn.dataset.inputType, opciones);
            btn.closest('.opciones-rapidas-menu').classList.add('hidden');
        }

        // --- Aplicar escala rápida para columnas de matriz ---
        if (target.closest('.escala-rapida-col')) {
            const btn = target.closest('.escala-rapida-col');
            const escala = ESCALAS_PREDEFINIDAS[btn.dataset.escala];
            if (escala && escala.opciones) {
                aplicarEscalaRapidaCols(btn.dataset.idPregunta, escala.opciones);
            }
            btn.closest('.opciones-rapidas-menu-cols').classList.add('hidden');
        }

        // --- Escala numérica para columnas de matriz ---
        if (target.closest('.escala-rapida-num-col')) {
            const btn = target.closest('.escala-rapida-num-col');
            const input = btn.parentElement.querySelector('.escala-num-input-col');
            const n = parseInt(input.value) || 5;
            const opciones = [];
            for (let i = 1; i <= Math.min(n, 20); i++) opciones.push(String(i));
            aplicarEscalaRapidaCols(btn.dataset.idPregunta, opciones);
            btn.closest('.opciones-rapidas-menu-cols').classList.add('hidden');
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
            const tarjeta = document.getElementById(idPregunta);
            const columnasContainer = tarjeta.querySelector('.columnas-container');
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
            actualizarPreviewMatriz(tarjeta);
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

    // Cerrar menús de opciones rápidas al hacer clic fuera
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.opciones-rapidas-container')) {
            document.querySelectorAll('.opciones-rapidas-menu, .opciones-rapidas-menu-cols').forEach(m => {
                m.classList.add('hidden');
            });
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
        
        // Validación de tamaño: máximo 1.5MB
        const maxSize = 1.5 * 1024 * 1024; // 1.5MB en bytes
        if (file.size > maxSize) {
            // Eliminar mensaje de error anterior si existe
            const errorPrevio = activeImageTarget.querySelector('.image-error-msg');
            if (errorPrevio) errorPrevio.remove();

            // Crear y mostrar mensaje de error en la UI
            const errorDiv = document.createElement('div');
            errorDiv.className = 'image-error-msg text-sm text-red-600 dark:text-red-400 mt-2 font-semibold bg-red-100 dark:bg-red-900/30 p-2 rounded flex items-center gap-2';
            errorDiv.innerHTML = `
                <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
                </svg>
                La imagen supera el límite de 1.5MB. Selecciona una más pequeña.
            `;
            
            // Insertar el error al final de la opción activa
            activeImageTarget.appendChild(errorDiv);
            
            // Desaparecer después de 5 segundos
            setTimeout(() => {
                if (errorDiv.parentNode) errorDiv.remove();
            }, 5000);

            e.target.value = ''; // Limpiar el input para permitir intentar de nuevo
            activeImageTarget = null; // Resetear el objetivo
            return;
        }

        const reader = new FileReader();

        reader.onload = () => {
            // Eliminar cualquier error anterior si la carga es exitosa
            const errorPrevio = activeImageTarget.querySelector('.image-error-msg');
            if (errorPrevio) errorPrevio.remove();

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

    // --- FUNCIÓN PARA PRE-CARGAR DATOS DE UNA ENCUESTA EXISTENTE ---
    const precargarEncuesta = (data) => {
        // Rellenar campos generales
        document.getElementById('titulo').value = data.titulo || '';
        document.getElementById('descripcion').value = data.descripcion || '';
        document.getElementById('comunidad').value = data.comunidad || '';
        const statusSelect = document.getElementById('status');
        if (data.status) {
            statusSelect.value = data.status;
        }

        // Crear preguntas pre-cargadas
        if (data.preguntas && data.preguntas.length > 0) {
            data.preguntas.forEach(pregunta => {
                const idPregunta = agregarPregunta(pregunta._question, pregunta._type);
                const tarjeta = document.getElementById(idPregunta);

                if (pregunta._type === 'unica' || pregunta._type === 'multiple') {
                    const inputType = pregunta._type === 'unica' ? 'radio' : 'checkbox';
                    const opcionesContainer = tarjeta.querySelector('.opciones-container');
                    if (opcionesContainer && pregunta._options) {
                        pregunta._options.forEach(op => {
                            let imagenSrc = '';
                            if (op.imagen && op.imagen !== 0 && op.imagen !== '0') {
                                // Check if it already has data: prefix
                                imagenSrc = op.imagen.startsWith('data:') ? op.imagen : `data:image/jpeg;base64,${op.imagen}`;
                            }
                            agregarOpcionAContenedor(opcionesContainer, idPregunta, inputType, op.text_opcion, imagenSrc);
                        });
                    }
                } else if (pregunta._type === 'matriz_unica' || pregunta._type === 'matriz_multiple') {
                    // Pre-cargar filas (opciones)
                    const filasContainer = tarjeta.querySelector('.filas-container');
                    if (filasContainer && pregunta._options) {
                        pregunta._options.forEach(op => {
                            const numFila = Date.now() + Math.random();
                            let imagenDisplay = 'none';
                            let imagenSrc = '';
                            if (op.imagen && op.imagen !== 0 && op.imagen !== '0') {
                                imagenSrc = op.imagen.startsWith('data:') ? op.imagen : `data:image/jpeg;base64,${op.imagen}`;
                                imagenDisplay = 'block';
                            }
                            const filaHTML = `
                                <div class="fila-item create-survey-card dark:bg-gray-800 p-2 rounded-lg border border-gray-200 dark:border-gray-600">
                                    <div class="flex items-center gap-3">
                                        <input type="text" name="${idPregunta}_fila_${numFila}_texto" class="w-full bg-transparent focus:outline-none text-sm" placeholder="Texto de la fila" value="${op.text_opcion}" required>
                                        <button type="button" class="add-image-btn text-gray-400 hover:text-indigo-500 p-1 rounded-md">
                                            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M4 3a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V5a2 2 0 00-2-2H4zm12 12H4l4-8 3 6 2-4 3 6z" clip-rule="evenodd" /></svg>
                                        </button>
                                        <button type="button" class="eliminar-fila-columna text-gray-400 hover:text-red-500 p-1 rounded-md">
                                            <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
                                        </button>
                                    </div>
                                    <div class="image-preview-wrapper mt-2" style="display: ${imagenDisplay};">
                                        <img src="${imagenSrc}" class="image-preview h-24 w-24 object-cover rounded-md border border-gray-200 dark:border-gray-600"/>
                                        <input type="hidden" name="${idPregunta}_fila_${numFila}_imagen" class="image-hidden-input" value="${imagenSrc}">
                                        <button type="button" class="remove-image-btn text-xs text-red-500 hover:underline mt-1">Quitar imagen</button>
                                    </div>
                                </div>
                            `;
                            filasContainer.insertAdjacentHTML('beforeend', filaHTML);
                        });
                    }

                    // Pre-cargar columnas (subopciones)
                    const columnasContainer = tarjeta.querySelector('.columnas-container');
                    if (columnasContainer && pregunta._subOptions) {
                        pregunta._subOptions.forEach(sub => {
                            const numColumna = Date.now() + Math.random();
                            const columnaHTML = `
                                <div class="flex items-center gap-2">
                                    <input type="text" name="${idPregunta}_columna_${numColumna}" class="w-full create-survey-card dark:bg-gray-800 border-gray-300 dark:border-gray-600 rounded-md shadow-sm text-sm p-2" placeholder="Texto de la columna" value="${sub.text_opcion}" required>
                                    <button type="button" class="eliminar-fila-columna text-gray-400 hover:text-red-500 p-1">
                                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
                                    </button>
                                </div>
                            `;
                            columnasContainer.insertAdjacentHTML('beforeend', columnaHTML);
                        });
                    }

                    // Actualizar preview de la matriz
                    actualizarPreviewMatriz(tarjeta);
                }
            });
        }
    };

    // --- INICIALIZACIÓN ---
    botonAgregarPregunta.addEventListener('click', () => agregarPregunta());

    // Inicializar SortableJS para drag & drop
    initSortable();

    // Si hay datos pre-cargados, cargarlos; si no, añadir primera pregunta vacía
    if (window.encuestaDataPreload) {
        precargarEncuesta(window.encuestaDataPreload);
    } else {
        agregarPregunta();
    }
    ajustarTextareas(); // Ajustar textareas al cargar
});