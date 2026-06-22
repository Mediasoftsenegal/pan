window.djangoMediaBrowser = function (callback, value, meta) {
    var filetype = meta.filetype || 'image';  // 'image' ou 'media' selon le dialogue ouvert
    var url = '/media-browser/?filetype=' + filetype;

    tinymce.activeEditor.windowManager.openUrl({
        title: 'Choisir un média',
        url: url,
        width: 760,
        height: 560,
        onMessage: function (dialogApi, details) {
            if (details.mceAction === 'insertMedia') {
                callback(details.content);
                dialogApi.close();
            }
        }
    });

    return false;
};