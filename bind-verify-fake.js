/* eslint-disable */
var nc_token = ["FFFF0N00000000006F63", (new Date()).getTime(), Math.random()].join(':');
var sessionId = '';
var sig = '';
var scene = "coupon";

// 保持原来的 API 接口 - 模仿 noCaptcha 构造函数
function noCaptcha(options) {
    var self = this;
    self.options = options;
    self.callback = options.callback;
    
    // 初始化语言字典
    self.langs = {
        cn: {
            _startTEXT: "滑块，拖动到最右边",
            _yesTEXT: "验证通过",
            _error300: "哎呀，出错了，点击<a href=\"javascript:__nc.reset()\">刷新</a>再来一次",
            _errorNetwork: "网络不给力，请<a href=\"javascript:__nc.reset()\">点击刷新</a>"
        }
    };
    
    // 伪造验证通过函数 - 不调用阿里服务
    function fakeVerification() {
        // 生成伪造的验证数据
        var fakeData = {
            csessionid: "fake_session_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9),
            sig: "fake_sig_" + Math.random().toString(36).substr(2, 16),
            token: nc_token
        };
        
        // 调用原有的回调函数
        sessionId = fakeData.csessionid;
        sig = fakeData.sig;
        
        if (self.callback) {
            self.callback(fakeData);
        }
        
        console.log("Fake verification passed:", fakeData);
        $(".nc-container").attr("nc_sig", sig);
        $(".nc-container").attr("nc_token", nc_token);
        $(".nc-container").attr("nc_sessionId", sessionId);
        
        // 显示验证通过的UI状态
        showVerificationSuccess();
    }
    
    // 显示验证通过的UI状态
    function showVerificationSuccess() {
        var $container = $(self.options.renderTo || "#captcha");
        
        // 添加验证通过的样式和文本
        $container.html('<div class="nc_scale" style="position: relative; width: 100%; height: 40px; background: #e8e8e8; text-align: center; line-height: 40px; color: #666; overflow: hidden;">' +
            '<div class="nc_bg" style="position: absolute; left: 0; top: 0; height: 100%; background: #7ac23c; width: 100%;"></div>' +
            '<span class="nc_iconfont btn_ok" style="font-size: 24px; color: #fff; margin-right: 10px;">✓</span>' +
            '<span class="nc-lang-cnt" data-nc-lang="_yesTEXT" style="color: #fff; font-weight: bold;">' + (self.langs.cn._yesTEXT || '验证通过') + '</span>' +
            '</div>');
    }
    
    // 监听滑块区域的点击/触摸事件 - 只要有交互就触发伪造验证
    $(document).on('mousedown touchstart', (self.options.renderTo || "#captcha") + ' .nc_btn, ' + (self.options.renderTo || "#captcha"), function(e) {
        // 如果已经验证通过，不再重复处理
        if ($(".nc-container").attr('nc_sig')) {
            return;
        }
        
        // 延迟一点执行，模拟真实滑动的时间
        setTimeout(function() {
            fakeVerification();
        }, 300);
    });
    
    // 暴露 upLang 方法（保持兼容性）
    self.upLang = function(lang, langMap) {
        if (!self.langs[lang]) {
            self.langs[lang] = {};
        }
        // 合并语言字典
        $.extend(self.langs[lang], langMap);
        return self;
    };
    
    // 暴露重置函数
    self.reset = function() {
        console.log("Reset fake captcha");
        $(".nc-container").attr('nc_sig', '');
        $(".nc-container").attr('nc_token', '');
        $(".nc-container").attr('nc_sessionId', '');
        
        var startText = self.langs.cn && self.langs.cn._startTEXT ? self.langs.cn._startTEXT : "滑块，拖动到最右边";
        
        // 恢复初始滑块UI
        $(self.options.renderTo || "#captcha").html('<div class="nc_scale" style="position: relative; width: 100%; height: 40px; background: #e8e8e8; text-align: center; line-height: 40px; color: #666; overflow: hidden;">' +
            '<span class="nc_lang-cnt" data-nc-lang="_startTEXT" style="position: relative; z-index: 1;">' + startText + '</span>' +
            '<div class="nc_btn nc_btn_left nc_iconfont" style="position: absolute; left: 0; top: 0; width: 40px; height: 100%; background: #fff; border: 1px solid #ccc; cursor: pointer; display: flex; align-items: center; justify-content: center;">' +
            '<span style="font-size: 16px;">→</span>' +
            '</div>' +
            '</div>');
    };
    
    // 初始化时渲染默认的滑块UI（保持原样）
    self.reset();
    
    // 保存到全局，保持兼容性
    window.__nc = this;
    
    return this;
}

// 注册到全局
window.noCaptcha = noCaptcha;

$(function () {
    // 原来的配置和初始化 - 和原版保持一致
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
                // 不请求任何阿里接口，全部本地处理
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
    var nc = new noCaptcha(NC_Opt);
    nc.upLang('cn', {
        _startTEXT: "滑块，拖动到最右边",
        _yesTEXT: "验证通过",
        _error300: "哎呀，出错了，点击<a href=\"javascript:__nc.reset()\">刷新</a>再来一次",
        _errorNetwork: "网络不给力，请<a href=\"javascript:__nc.reset()\">点击刷新</a>",
    });
});
