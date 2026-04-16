/* eslint-disable */
var nc_token = ["FFFF0N00000000006F63", (new Date()).getTime(), Math.random()].join(':');
var sessionId = '';
var sig = '';
var scene = "coupon";

$(function () {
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
        console.log("Fake verification passed:", fakeData);
        $(".nc-container").attr("nc_sig", sig);
        $(".nc-container").attr("nc_token", nc_token);
        $(".nc-container").attr("nc_sessionId", sessionId);
        
        // 显示验证通过的UI状态
        showVerificationSuccess();
    }
    
    // 显示验证通过的UI状态
    function showVerificationSuccess() {
        var $container = $("#captcha");
        
        // 添加验证通过的样式和文本
        $container.html('<div class="nc_scale" style="position: relative; width: 100%; height: 40px; background: #e8e8e8; text-align: center; line-height: 40px; color: #666; overflow: hidden;">' +
            '<div class="nc_bg" style="position: absolute; left: 0; top: 0; height: 100%; background: #7ac23c; width: 100%;"></div>' +
            '<span class="nc_iconfont btn_ok" style="font-size: 24px; color: #fff; margin-right: 10px;">✓</span>' +
            '<span class="nc-lang-cnt" data-nc-lang="_yesTEXT" style="color: #fff; font-weight: bold;">验证通过</span>' +
            '</div>');
    }
    
    // 监听滑块区域的点击/触摸事件 - 只要有交互就触发伪造验证
    $(document).on('mousedown touchstart', '#captcha', function(e) {
        // 如果已经验证通过，不再重复处理
        if ($(".nc-container").attr('nc_sig')) {
            return;
        }
        
        // 延迟一点执行，模拟真实滑动的时间
        setTimeout(function() {
            fakeVerification();
        }, 300);
    });
    
    // 暴露全局重置函数（保持兼容性）
    window.__nc = {
        reset: function() {
            console.log("Reset fake captcha");
            $(".nc-container").attr('nc_sig', '');
            $(".nc-container").attr('nc_token', '');
            $(".nc-container").attr('nc_sessionId', '');
            
            // 恢复初始滑块UI
            $("#captcha").html('<div class="nc_scale" style="position: relative; width: 100%; height: 40px; background: #e8e8e8; text-align: center; line-height: 40px; color: #666; overflow: hidden;">' +
                '<span class="nc_lang-cnt" data-nc-lang="_startTEXT" style="position: relative; z-index: 1;">滑块，拖动到最右边</span>' +
                '<div class="nc_btn nc_btn_left nc_iconfont" style="position: absolute; left: 0; top: 0; width: 40px; height: 100%; background: #fff; border: 1px solid #ccc; cursor: pointer; display: flex; align-items: center; justify-content: center;">' +
                '<span style="font-size: 16px;">→</span>' +
                '</div>' +
                '</div>');
        }
    };
    
    // 初始化时渲染默认的滑块UI（保持原样）
    window.__nc.reset();
});
