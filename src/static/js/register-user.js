document.addEventListener("DOMContentLoaded", function () {
    var botonCrear = document.getElementById("botonCrear");
    var name = document.getElementById("name");
    var username = document.getElementById("username");
    var password1 = document.getElementById("password1");
    var password2 = document.getElementById("password2");
    var user_type = document.getElementById("user_type");
    var subir_fotoF = document.getElementById("subir_fotoF");
    var subir_fotoT = document.getElementById("subir_fotoT");

    // Función para convertir archivos a base64
    function toBase64(file) {
        return new Promise((resolve, reject) => {
            var reader = new FileReader();
            reader.onload = function (e) {
                resolve(e.target.result);
            };
            reader.onerror = function (e) {
                reject(e);
            };
            reader.readAsDataURL(file);
        });
    }

    botonCrear.addEventListener("click", async function (event) {
        event.preventDefault();

        var informacion = {
            name: name.value,
            username: username.value,
            password1: password1.value,
            password2: password2.value,
            user_type: user_type.value,
        };

        if (subir_fotoF.files.length > 0) {
            informacion.fotoF = await toBase64(subir_fotoF.files[0]);
        }

        if (subir_fotoT.files.length > 0) {
            informacion.fotoT = await toBase64(subir_fotoT.files[0]);
        }

        fetch("/register_user", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": document.querySelector('input[name="csrf_token"]').value,
            },
            body: JSON.stringify(informacion),
        })
        .then((response) => response.json())
        .then((data) => {
            console.log(data);
            if (data.success) {
                window.location.reload(); // Recargar la página solo si la respuesta es exitosa
            } else {
                console.error("Error en el registro:", data.message);
            }
        })
        .catch((error) => console.error("Error:", error));
    });
});
