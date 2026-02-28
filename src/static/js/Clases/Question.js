export class Question{
    constructor(id = null, question, type, options = [], subOptions = []){
        this._id = id;
        this._question = question;
        this._type = type;
        this._options = options;
        this._subOptions = subOptions; // Optional sub-options for all options
    }


    get id() {
        return this._id;
    }

    set id(value) {
        this._id = value;
    }

    get question() {
        return this._question;
    }

    set question(value) {
        this._question = value;
    }

    get type() {
        return this._type;
    }

    set type(value) {
        this._type = value;
    }

    get options() {
        return this._options;
    }

    set options(value) {
        this._options = value;
    }

    get subOptions() {
        return this._subOptions;
    }

    set subOptions(value) {
        this._subOptions = value;
    }
}