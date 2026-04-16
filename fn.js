/* eslint-disable */
$(function() {
  let couponId = 0;
  let couponName = '';
  function browserRedirect() {
      var sUserAgent = navigator.userAgent.toLowerCase();
      var bIsIphoneOs = sUserAgent.match(/iphone os/i) == "iphone os";
      var bIsMidp = sUserAgent.match(/midp/i) == "midp";
      var bIsUc7 = sUserAgent.match(/rv:1.2.3.4/i) == "rv:1.2.3.4";
      var bIsUc = sUserAgent.match(/ucweb/i) == "ucweb";
      var bIsAndroid = sUserAgent.match(/android/i) == "android";
      var bIsCE = sUserAgent.match(/windows ce/i) == "windows ce";
      var bIsWM = sUserAgent.match(/windows mobile/i) == "windows mobile";
      if (bIsIphoneOs || bIsMidp || bIsUc7 || bIsUc || bIsAndroid || bIsCE || bIsWM) {
          $(".p_title").hide();
      }
      else{
          $(".p_title").show();
      }
  }
  browserRedirect();
  $("input,select").blur(function(){
  setTimeout(function() {
      var scrollHeight = document.documentElement.scrollTop || document.body.scrollTop || 0;
      window.scrollTo(0, Math.max(scrollHeight - 1, 0));

                }, 100);

        })
   var view_height = document.documentElement.clientHeight;
   $(".page").css({
      "min-height":view_height,
      "background":"#ff6428"
    }
   )
   var current_domain = window.location.protocol+"//"+window.location.host;
   // 获取url参数
   function getQueryString(name) {
      var reg = new RegExp("(^|&)" + name + "=([^&]*)(&|$)", "i");
      var reg_rewrite = new RegExp("(^|/)" + name + "/([^/]*)(/|$)", "i");
      var r = window.location.search.substr(1).match(reg);
      var q = window.location.pathname.substr(1).match(reg_rewrite);
      if(r != null){
          return unescape(r[2]);
      }else if(q != null){
          return unescape(q[2]);
      }else{
          return null;
      }
  }

    var token_id=getQueryString('token');
    var sign_id=getQueryString('sign');
    var phone_id = getQueryString('phone');
    var ssoid
    if (getQueryString('ssoid')) {
      ssoid = getQueryString('ssoid')
    }
    if(sign_id && phone_id){
      $(".get").removeClass("no_login").addClass("has_login");
    }
    $(".has_login").click(function(){
      var phone_id = getQueryString('phone');
      var token_id=getQueryString('token');
      var sign_id=getQueryString('sign');
      var default_setting = {
          token:token_id,
          phone: phone_id,
          validateCode: ' ',
          sign:sign_id,
          ssoid: ssoid
      };
      var setting = $.extend({}, default_setting);
      // send request && change select options
      $.get(current_domain + '/api/coupon/receive', setting, function(result) {
          if (result.status == 0) {
              var new_phone = phone_id.substr(0,3) + "****" + phone_id.substr(7);
              var crmCode =  $(".p_title").attr("crmId");
              $.get("http://dc.offcn.com:8100/a.gif", {sid:crmCode, mobile:phone_id});
              $(".popup").hide();
              $(".shadow").show();
              $(".success_popup").show();
              $(".success_popup .use_phone").html(new_phone);
              if(result.data.isSuccess && result.data.ssoId > 0){
                window.collectEvent('config',{
                  user_unique_id: result.data.ssoId.toString()
                })
              }
              // 新增数据埋点  埋点14:优惠券领取成功
              var ZGSourceFromList = ['弹窗广告','banner','Cube 魔方','侧边位','push','通用链接','课程列表','搜索列表','扫一扫','选课账单','订单页面','火山APP弹窗','其他'];
              var sourceFrom = getQueryString('sourcefrom') || 13;
              window.collectEvent('coupon_draw_success', {
                coupon_draw_way: ZGSourceFromList[sourceFrom - 1],
                coupon_id: couponId,
                coupon_name: couponName,
                user_phone: phone_id,
                coupon_amount: $('.common .use_mon .mon').html(),
                coupon_validity: $('.common .use_time').html()
              });
          } else {
            if (result.message == '优惠券已领取到最大限额') {
              alert('很抱歉，你已经领取过了，无法重复领取');
            } else if(result.message == '优惠券已领取完毕'){
              alert('很抱歉，优惠券已领取完毕，无法领取');
            } else{
              alert('很抱歉，领取失败，请稍后重试');
            }
          }
      });
    })
   $.ajax({
        url: current_domain + '/api/coupon/detail?token=' + token_id,
        type : "get",
        async : true,
        success: function(data) {
          var data =data.data;
          couponId = data.id;
          couponName = data.name;
          var myDate = new Date;

          $(".p_title").attr("crmId",data.crmCode);
          var endtime = new Date(data.validEndTime.replace(/-/g,'/'));

          console.log(endtime);
          console.log(myDate);

          if(myDate > endtime && data.validTimeType !=2 ){
            $(".get").hide();
            $(".failure").show();
          }

          if(data.issueStatus == 2){
            $(".get").hide();
            $(".failure").show();
          }
          if(data.status != 2){
            window.location.href = "http://www.eoffcn.com/404.html/";
          }

          var time;
          if(data.validTimeType == 2){
            time = '自领取后'+data.receiveAfterDay+'天内可用';
          }else{
            time = data.validStartTime.replace(/-/g, "/").split(" ")[0] + ' - ' + data.validEndTime.replace(/-/g, "/").split(" ")[0]
          }

          if(data.withAmount == 0 || data.type == 2){
            var swiper_html = '<div class="use_mon"><span class="mon">' + data.couponMoney + '</span>元</div>'+
					'<div class="use_rule">无使用门槛</div>' +
					'<div class="use_time">有效期：' + time +'</div>';
          }else{
            var swiper_html = '<div class="use_mon"><span class="mon">' + data.couponMoney + '</span>元</div>'+
					'<div class="use_rule">满' + data.withAmount + '元可用</div>' +
					'<div class="use_time">有效期：' + time +'</div>';
          }
          $(".use_juan").html(swiper_html);
          $('.no_use_div .content p').html(data.useDetail);
        }
    });
    // $.ajax({
    //   url: current_domain + '/api/coupon/apply_range?token=' + token_id,
    //   type : "get",
    //   async : true,
    //   success: function(data) {
    //     var data = data.data;
    //     var p_html = '';

    //     if(data.nameArr.length>=10){
    //       $(".page .content>p").css({
    //         "height":"6rem"
    //       })
    //     }
    //     $.each(data.nameArr, function(i, item) {
    //       p_html += '<p>' + item + '</p>';
    //     })
    //     $(".no_use_div p").html(p_html);
    //     if(data.used == 1){
    //       $(".application>span").html('适用范围说明');
    //       $(".no_use_goods>span").html('适用范围说明');
    //       $(".no_use_div .h1").html('可用商品');
    //       $(".no_use_div .h2").html('此优惠券可用于以下范围');
    //       return;
    //     }
    //     if(data.used == 2){
    //       $(".application>span").html('仅部分商品可用');
    //       $(".no_use_goods>span").html('仅部分商品可用');
    //       $(".no_use_div .h1").html('可用商品');
    //       $(".no_use_div .h2").html('此优惠券仅以下商品可用');
    //       return;
    //     }else{
    //       $(".application>span").html('部分商品不可用');
    //       $(".no_use_goods>span").html('部分商品不可用');
    //       $(".no_use_div .h1").html('不可用商品');
    //       $(".no_use_div .h2").html('此优惠券以下商品不可用');
    //     }
    //   }
    // });
	$(".no_login").click(function () {
    $(".popup").show();
    $(".shadow").show();
    $(".no_use_div").hide();
    $(".cancel").attr("val",'');
	})
	$(".cancel").click(function () {
    $(".popup").hide();
    $(".shadow").hide();
	})
	$(".no_use_goods,.application").click(function () {
    $(".no_use_div").show();
    $(".shadow").show();
  })
	$(".popup .cancel").click(function () {
    $(this).parent().hide();
    $(".shadow").hide();
    $("#phone").val("");
      javascript:__nc.reset();
      $("#message").val("");
    $(".cancel").attr("val",'Click');
    $(".nc-container").attr('nc_sig',''),
    $(".nc-container").attr('nc_token',''),
    $(".nc-container").attr('nc_sessionId','');
  })
  $(".application").click(function(){
    $(".no_use_div .close").addClass("success_close").removeClass("index_close");
  })
  $(".no_use_goods").click(function(){
    $(".no_use_div .close").addClass("index_close").removeClass("success_close");
  })
  $("body").on("click",".success_close",function(){
    $(".no_use_div").hide();
  })
  $("body").on("click",".index_close",function(){
    $(".no_use_div").hide();
    $(".shadow").hide();
  })
  $(".shadow").click(function(){
    $(".success_popup").hide();
    $(".popup").hide();
    $(".no_use_div").hide();
    $(".shadow").hide();
  })
  // get message
  $('#get_message').click(function() {
    var phone = $('#phone').val(),
        reg_phone = /^1[3456789]\d{9}$/,
        sig = $(".nc-container").attr('nc_sig'),
        nc_token = $(".nc-container").attr('nc_token'),
        sessionId = $(".nc-container").attr('nc_sessionId');

    if (phone === '') {
        alert('请输入手机号');
        return false;
    }
    if (!reg_phone.test(phone)) {
        alert('请输入合法的手机号，目前仅支持中国大陆手机号');
        return false;
    }
    if (!sig) {
      alert('请拖动滑块进行验证');
      return false;
    }
    // countdown 1 minute
    var $this = $(this), $that = $('#countdown');
    $this.hide();
    $that.show();
    var countdown = 60;
    var T = setInterval(function() {
        if (countdown <= 0) {
            countdown = 60;
            $this.show();
            $that.hide();
            clearInterval(T);
        }
        var isClick = $(".cancel").attr("val");
        if(isClick){
          countdown = 60;
          $this.show();
          $that.hide();
          clearInterval(T);
        }
        countdown--;
        $that.html('重发验证码(' + countdown + 's)');
    }, 1000);
    var data = {
       'phone':phone,
       'ncToken': nc_token,
       'csessionid':sessionId,
       'sig': sig
      };
    // send request
    $.post(current_domain + '/api/coupon/nch' , data, function(result) {
        if (result.status == 0) {
            alert('短信已发送到您的手机，请注意查收');
        }else {
            alert(result.message);
        }
    });
});

// open course
$('.confirm').click(function() {
    var phone = $('#phone').val(),
        message = $('#message').val(),
        reg_phone = /^1[3456789]\d{9}$/,
        sig = $(".nc-container").attr('nc_sig');
    if (phone === '') {
        alert('请输入手机号');
        return false;
    }
    if (!reg_phone.test(phone)) {
        alert('请输入合法的手机号，目前仅支持中国大陆手机号');
        return false;
    }
    if (!sig) {
      alert('请拖动滑块进行验证');
      return false;
    }
    if (message === '') {
        alert('请输入发送到您手机上的验证码');
        return false;
    }

    var default_setting = {
        token:token_id,
        phone: phone,
        validateCode: message,
    };
    var setting = $.extend({}, default_setting);

    // send request && change select options
    $.get(current_domain + '/api/coupon/receive', setting, function(result) {
        if (result.status == 0) {
            var crmCode =  $(".p_title").attr("crmId");
            $.get("http://dc.offcn.com:8100/a.gif", {sid:crmCode, mobile:phone});
            var new_phone = phone.substr(0,3) + "****" + phone.substr(7);
            $(".popup").hide();
            $(".success_popup").show();
            $(".success_popup .use_phone").html(new_phone);
            $(".cancel").attr("val",'Click');
            $("#phone").val("");
            javascript:__nc.reset();
            $("#message").val("");
            if(result.data.isSuccess && result.data.ssoId > 0){
              window.collectEvent('config',{
                user_unique_id: result.data.ssoId.toString()
              })
            }
            // 新增数据埋点  埋点14:优惠券领取成功
            var ZGSourceFromList = ['弹窗广告','banner','Cube 魔方','侧边位','push','通用链接','课程列表','搜索列表','扫一扫','选课账单','订单页面','火山APP弹窗','其他'];
            var sourceFrom = getQueryString('sourcefrom') || 13;
            window.collectEvent('coupon_draw_success', {
              coupon_draw_way: ZGSourceFromList[sourceFrom - 1],
              coupon_id: couponId,
              coupon_name: couponName,
              user_phone: phone,
              coupon_amount: $('.common .use_mon .mon').html(),
              coupon_validity: $('.common .use_time').html()
            });
        } else {
          if (result.message == '优惠券已领取到最大限额') {
            alert('很抱歉，你已经领取过了，无法重复领取');
          } else if(result.message == '优惠券已领取完毕'){
            alert('很抱歉，优惠券已领取完毕，无法领取');
          } else{
            alert('很抱歉，领取失败，请稍后重试');
          }
        }
    });
});
})
