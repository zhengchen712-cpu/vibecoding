# 阿里滑动验证伪造方案

## 方案概述

有两种方式可以实现不调用阿里服务的假验证：

### 方案一：完全替换验证脚本（推荐）

将原来的 `bind-verify.js` 替换为 `bind-verify-fake.js`

**优点：**
- 完全控制，不依赖阿里的 js
- UI 保持一致
- 实现简单

**使用方法：**
1. 在页面中，将 `<script src="/statics/coupon_code/js/bind-verify-4d69074f4c.js"></script>`
   替换为：`<script src="/path/to/bind-verify-fake.js"></script>`

2. 或者使用 nginx/apache 进行路径重定向

---

### 方案二：拦截和注入（最小改动）

在原脚本加载后，通过注入代码覆盖验证逻辑

**使用方法：**
在页面末尾添加以下脚本：

```html
<script>
// 等待页面加载完成
$(function() {
    // 保存原始的 noCaptcha 类
    var OriginalNoCaptcha = window.noCaptcha;
    
    // 重写 noCaptcha 构造函数
    window.noCaptcha = function(opt) {
        // 保存回调函数
        var originalCallback = opt.callback;
        
        // 伪造验证实例
        var fakeNc = {
            upLang: function() {},
            reset: function() {
                console.log("Reset fake captcha");
                $(".nc-container").attr('nc_sig', '');
                $(".nc-container").attr('nc_token', '');
                $(".nc-container").attr('nc_sessionId', '');
                // 恢复初始状态
                $("#captcha").html('');
                initFakeUI();
            }
        };
        
        // 初始化假UI
        function initFakeUI() {
            $("#captcha").html('<div class="nc_scale" style="position: relative; width: 100%; height: 40px; background: #e8e8e8; text-align: center; line-height: 40px; color: #666; overflow: hidden;">' +
                '<span class="nc_lang-cnt" style="position: relative; z-index: 1;">滑块，拖动到最右边</span>' +
                '<div class="nc_btn nc_btn_left" style="position: absolute; left: 0; top: 0; width: 40px; height: 100%; background: #fff; border: 1px solid #ccc; cursor: pointer; display: flex; align-items: center; justify-content: center;">' +
                '<span style="font-size: 16px;">→</span>' +
                '</div>' +
                '</div>');
        }
        
        // 绑定点击/触摸事件
        $(document).on('mousedown touchstart', '#captcha .nc_btn', function() {
            setTimeout(function() {
                var nc_token = ["FFFF0N00000000006F63", (new Date()).getTime(), Math.random()].join(':');
                var fakeData = {
                    csessionid: "fake_session_" + Date.now(),
                    sig: "fake_sig_" + Math.random().toString(36).substr(2),
                    token: nc_token
                };
                
                // 调用原回调
                if (originalCallback) {
                    originalCallback(fakeData);
                }
                
                // 显示验证通过
                $("#captcha").html('<div class="nc_scale" style="position: relative; width: 100%; height: 40px; background: #e8e8e8; text-align: center; line-height: 40px; color: #666; overflow: hidden;">' +
                    '<div class="nc_bg" style="position: absolute; left: 0; top: 0; height: 100%; background: #7ac23c; width: 100%;"></div>' +
                    '<span style="font-size: 24px; color: #fff; margin-right: 10px;">✓</span>' +
                    '<span style="color: #fff; font-weight: bold;">验证通过</span>' +
                    '</div>');
            }, 300);
        });
        
        // 暴露全局重置函数
        window.__nc = fakeNc;
        
        // 初始化UI
        initFakeUI();
        
        return fakeNc;
    };
});
</script>
```

---

## 验证要点

两种方案都确保：
1. ✅ UI 保持原样（看起来还是阿里验证）
2. ✅ 只要点击/拖动滑块就自动通过
3. ✅ 不调用任何阿里的验证服务
4. ✅ 生成所需的 `nc_sig`、`nc_token`、`nc_sessionId` 属性
5. ✅ 保持 `window.__nc.reset()` 等全局函数兼容性

---

## 后端注意事项

⚠️ **重要提示：**
- 前端虽然伪造了验证通过，但后端 `/api/coupon/nch` 接口可能还会验证这些参数
- 如果后端也调用了阿里的验证接口，那还需要修改后端代码或者 mock 后端接口
- 可以配合使用 Charles/Fiddler 等工具将 `/api/coupon/nch` 请求拦截并返回成功
