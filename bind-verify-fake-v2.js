/* eslint-disable */
/**
 * 阿里云验证码 2.0 伪造版本
 * 完全不调用阿里云服务，点击/拖动即可自动通过验证
 * 适用于：逆向练习、测试、绕过验证码
 */

(function() {
    // 保存语言配置
    var langs = {
        cn: {
            _startTEXT: "滑块，拖动到最右边",
            _yesTEXT: "验证通过",
            _error300: "哎呀，出错了，点击<a href=\"javascript:__nc.reset()\">刷新</a>再来一次",
            _errorNetwork: "网络不给力，请<a href=\"javascript:__nc.reset()\">点击刷新</a>",
        }
    };

    // 主初始化函数 - 适配验证码 2.0 API
    window.initAliyunCaptcha = function(options) {
        var self = {};
        
        // 默认配置
        var config = $.extend({
            SceneId: "",
            mode: "popup",
            element: "#captcha",
            button: null,
            slideStyle: {
                width: 360,
                height: 40
            },
            success: function(captchaVerifyParam) {},
            fail: function(result) {},
            error: function(errorCode) {},
            getInstance: function(instance) {}
        }, options);

        // 生成伪造的 captchaVerifyParam (base64 格式，符合 2.0 要求)
        function generateFakeCaptchaVerifyParam() {
            var fakeData = {
                sessionId: "fake_session_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9),
                sig: "fake_sig_" + Math.random().toString(36).substr(2, 16),
                token: ["FFFF0N00000000006F63", Date.now(), Math.random()].join(':'),
                sceneId: config.SceneId,
                timestamp: Date.now()
            };
            // 转成 base64，符合阿里云 2.0 格式
            return btoa(JSON.stringify(fakeData));
        }

        // 显示验证通过
        function showSuccess() {
            var $container = $(config.element);
            $container.html('<div class="nc_scale" style="position: relative; width: 100%; height: ' + config.slideStyle.height + 'px; background: #e8e8e8; text-align: center; line-height: ' + config.slideStyle.height + 'px; color: #666; overflow: hidden;">' +
                '<div class="nc_bg" style="position: absolute; left: 0; top: 0; height: 100%; background: #7ac23c; width: 100%;"></div>' +
                '<span class="nc_iconfont btn_ok" style="font-size: 24px; color: #fff; margin-right: 10px;">✓</span>' +
                '<span style="color: #fff; font-weight: bold;">验证通过</span>' +
                '</div>');

            // 生成伪造参数并调用成功回调
            var fakeParam = generateFakeCaptchaVerifyParam();
            console.log("Fake verification passed, captchaVerifyParam:", fakeParam);
            
            if (config.success) {
                config.success(fakeParam);
            }
        }

        // 重置验证码
        self.reset = function() {
            console.log("Reset fake captcha v2.0");
            var $container = $(config.element);
            var width = config.slideStyle.width || 360;
            var height = config.slideStyle.height || 40;
            
            $container.html('<div class="nc_scale" style="position: relative; width: ' + width + 'px; height: ' + height + 'px; background: #e8e8e8; text-align: center; line-height: ' + height + 'px; color: #666; overflow: hidden;">' +
                '<span class="nc_lang-cnt" style="position: relative; z-index: 1;">' + (langs.cn._startTEXT) + '</span>' +
                '<div class="nc_btn nc_btn_left nc_iconfont" style="position: absolute; left: 0; top: 0; width: 40px; height: 100%; background: #fff; border: 1px solid #ccc; cursor: pointer; display: flex; align-items: center; justify-content: center;">' +
                '<span style="font-size: 16px;">→</span>' +
                '</div>' +
                '</div>');
        };

        // 绑定交互事件 - 只要点击滑块区域就通过
        $(document).on('mousedown touchstart', config.element + ' .nc_btn, ' + config.element, function(e) {
            // 已经通过就不重复处理
            if ($(config.element).find('.nc_bg').length > 0) {
                return;
            }

            // 延迟模拟滑动时间
            setTimeout(function() {
                showSuccess();
            }, 300);
        });

        // 如果配置了触发按钮，绑定按钮点击弹出（但我们直接显示）
        if (config.button) {
            $(document).on('click', config.button, function() {
                // 弹窗模式我们直接显示在容器里
                self.reset();
            });
        }

        // 初始化
        self.reset();

        // 调用 getInstance 回调返回实例
        if (config.getInstance) {
            config.getInstance(self);
        }

        return self;
    };

    // 暴露全局
    window.AliyunCaptcha = window.AliyunCaptcha || {};
    window.__nc = window.__nc || {};

    console.log("Fake Aliyun Captcha v2.0 loaded");
})();
