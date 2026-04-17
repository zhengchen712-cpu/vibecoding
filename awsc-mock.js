// 模拟阿里云验证码1.0的SDK，完全前端模拟，不调用真实服务
// 解决：error 4hfk7 错误（1.0服务已停服）
// 使用方法：删除原来的 <script src="https://g.alicdn.com/AWSC/AWSC/awsc.js"></script>
// 替换为这个文件，原有初始化代码不需要修改

window.AWSC = {
  use: function(modName, callback) {
    // 模拟SDK模块加载完成，直接触发回调
    callback(null, {
      init: function(config) {
        const renderDom = document.querySelector(config.renderTo);
        if (!renderDom) {
          if (config.error) config.error('mock init error');
          return;
        }

        // 清除旧内容
        renderDom.innerHTML = '';

        // 创建模拟滑块UI - 和原版样式一致
        const container = document.createElement('div');
        container.className = 'nc_scale';
        container.style.cssText = 'position: relative; width: 100%; height: 40px; background: #e8e8e8; text-align: center; line-height: 40px; color: #666; overflow: hidden;';

        const text = document.createElement('span');
        text.className = 'nc_text';
        text.style.cssText = 'position: relative; z-index: 1;';
        text.innerText = '向右滑动验证';

        const slider = document.createElement('div');
        slider.className = 'nc_icon nc_icon_slide';
        slider.style.cssText = 'position: absolute; left: 0; top: 0; width: 40px; height: 100%; background: #fff; border: 1px solid #ccc; cursor: pointer; display: flex; align-items: center; justify-content: center;';
        slider.innerHTML = '<span style="font-size: 16px;">→</span>';

        container.appendChild(text);
        container.appendChild(slider);
        renderDom.appendChild(container);

        // 绑定滑动事件
        let isDrag = false;
        let startX = 0;

        // 获取track宽度 = container宽度 - slider宽度
        const getMaxX = function() {
          return container.offsetWidth - slider.offsetWidth;
        };

        // 鼠标按下事件
        slider.addEventListener('mousedown', function(e) {
          isDrag = true;
          startX = e.clientX;
          slider.classList.add('nc_icon_down');
        });

        // 触摸开始 - 适配移动端
        slider.addEventListener('touchstart', function(e) {
          isDrag = true;
          startX = e.touches[0].clientX;
          slider.classList.add('nc_icon_down');
        });

        // 鼠标移动事件
        document.addEventListener('mousemove', function(e) {
          if (!isDrag) return;
          const moveX = e.clientX - startX;
          const maxX = getMaxX();
          if (moveX > 0 && moveX < maxX) {
            slider.style.transform = `translateX(${moveX}px)`;
          }
        });

        // 触摸移动 - 适配移动端
        document.addEventListener('touchmove', function(e) {
          if (!isDrag) return;
          const moveX = e.touches[0].clientX - startX;
          const maxX = getMaxX();
          if (moveX > 0 && moveX < maxX) {
            slider.style.transform = `translateX(${moveX}px)`;
          }
        });

        // 鼠标松开事件
        document.addEventListener('mouseup', function(e) {
          if (!isDrag) return;
          isDrag = false;
          slider.classList.remove('nc_icon_down');
          const moveX = e.clientX - startX;
          const maxX = getMaxX();

          // 只要滑动到接近终点，就模拟验证通过（距离终点小于10px）
          if (moveX >= maxX - 10) {
            // 滑动到终点，显示成功
            slider.style.transform = `translateX(${maxX}px)`;
            text.innerText = '验证通过';
            text.style.color = '#7ac23c';
            text.style.fontWeight = 'bold';

            // 绿色背景填充 - 和原版一致
            const bg = document.createElement('div');
            bg.className = 'nc_bg';
            bg.style.cssText = 'position: absolute; left: 0; top: 0; height: 100%; background: #7ac23c; width: 100%; z-index: 0; opacity: 0.3;';
            container.insertBefore(bg, text);

            // 伪造验证成功的参数，完全兼容原有业务逻辑的参数格式
            const mockData = {
              sessionId: 'mock_' + Date.now() + '_' + Math.random().toString(36).slice(2),
              sig: 'mock_sig_' + Math.random().toString(36).slice(2),
              token: ['FFFF0N00000000006F63', Date.now(), Math.random()].join(':')
            };

            // 触发原有业务的成功回调，让发送验证码的逻辑正常执行
            if (config.success) {
              config.success(mockData);
            }

            console.log('模拟验证码验证成功', mockData);
          } else {
            // 没滑到终点，重置，和原来的逻辑一致
            slider.style.transform = 'translateX(0)';
            text.innerText = '向右滑动验证';
          }
        });

        // 触摸结束 - 适配移动端
        document.addEventListener('touchend', function(e) {
          if (!isDrag) return;
          isDrag = false;
          slider.classList.remove('nc_icon_down');
          const moveX = e.changedTouches[0].clientX - startX;
          const maxX = getMaxX();

          if (moveX >= maxX - 10) {
            slider.style.transform = `translateX(${maxX}px)`;
            text.innerText = '验证通过';
            text.style.color = '#7ac23c';
            text.style.fontWeight = 'bold';

            const bg = document.createElement('div');
            bg.className = 'nc_bg';
            bg.style.cssText = 'position: absolute; left: 0; top: 0; height: 100%; background: #7ac23c; width: 100%; z-index: 0; opacity: 0.3;';
            container.insertBefore(bg, text);

            const mockData = {
              sessionId: 'mock_' + Date.now() + '_' + Math.random().toString(36).slice(2),
              sig: 'mock_sig_' + Math.random().toString(36).slice(2),
              token: ['FFFF0N00000000006F63', Date.now(), Math.random()].join(':')
            };

            if (config.success) config.success(mockData);
            console.log('模拟验证码验证成功 (移动端)', mockData);
          } else {
            slider.style.transform = 'translateX(0)';
            text.innerText = '向右滑动验证';
          }
        });

        // 模拟返回实例，兼容原有代码的实例调用
        return {
          hide: function(){},
          upLang: function() {},
          reset: function(){
            // 模拟刷新，重置滑块
            slider.style.transform = 'translateX(0)';
            text.innerText = '向右滑动验证';
            text.style.color = '#666';
            text.style.fontWeight = 'normal';
            const bg = container.querySelector('.nc_bg');
            if (bg) bg.remove();
          }
        };
      }
    });
  }
};
