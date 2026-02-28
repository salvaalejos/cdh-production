export class Option{
    constructor(id, option, image = null){
        this._id = id;
        this._option = option;
        this._image = image; // Optional image for the option

    }


    get id() {
        return this._id;
    }

    set id(value) {
        this._id = value;
    }

    get option() {
        return this._option;
    }

    set option(value) {
        this._option = value;
    }

    get image() {
        return this._image;
    }

    set image(value) {
        this._image = value;
    }

}