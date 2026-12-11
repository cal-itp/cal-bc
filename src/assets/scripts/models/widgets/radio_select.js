(() => {
    const RADIO_SELECTOR = 'input[type="radio"][data-radio-select-group]';

    function uncheckOthersInGroup(radio) {
        const group = radio.dataset.radioSelectGroup;
        const selector = RADIO_SELECTOR + '[data-radio-select-group="' + group + '"]';

        document.querySelectorAll(selector).forEach((otherRadio) => {
            if (otherRadio !== radio) {
                otherRadio.checked = false;
            }
        });
    }

    document.addEventListener("change", (event) => {
        const element = event.target;
        if (element.matches?.(RADIO_SELECTOR) && element.checked) {
            uncheckOthersInGroup(element);
        }
    });
})();
