/* eslint-disable */
var nc_token = ["FFFF0N00000000006F63", (new Date()).getTime(), Math.random()].join(':');
var sessionId = '';
var sig = '';
var scene = "coupon";

$(function () {

    var NC_Opt =
        {
            renderTo: "#captcha",
            appkey: "FFFF0N00000000006F63",
            scene: scene,
            token: nc_token,
            customWidth: 518,
            trans:{"key1":"code0"},
            elementID: ["usernameID"],
            is_Opt: 0,
            language: "cn",
            isEnabled: true,
            timeout: 3000,
            times:5,
            apimap: {
                // 'analyze': '//a.com/nocaptcha/analyze.jsonp',
                // 'get_captcha': '//b.com/get_captcha/ver3',
                // 'get_captcha': '//pin3.aliyun.com/get_captcha/ver3'
                // 'get_img': '//c.com/get_img',
                // 'checkcode': '//d.com/captcha/checkcode.jsonp',
                // 'umid_Url': '//e.com/security/umscript/3.2.1/um.js',
                // 'uab_Url': '//aeu.alicdn.com/js/uac/909.js',
                // 'umid_serUrl': 'https://g.com/service/um.json'
            },
            callback: function (data) {
                sessionId = data.csessionid;
                sig = data.sig;
                console.log(data);
                $(".nc-container").attr("nc_sig",sig);
                $(".nc-container").attr("nc_token",nc_token);
                $(".nc-container").attr("nc_sessionId",sessionId);
            }
        }
    var nc = new noCaptcha(NC_Opt)
    nc.upLang('cn', {
        _startTEXT: "滑块，拖动到最右边",
        _yesTEXT: "验证通过",
        _error300: "哎呀，出错了，点击<a href=\"javascript:__nc.reset()\">刷新</a>再来一次",
        _errorNetwork: "网络不给力，请<a href=\"javascript:__nc.reset()\">点击刷新</a>",
    })
})
