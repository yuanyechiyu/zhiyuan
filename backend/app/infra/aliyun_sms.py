from alibabacloud_dypnsapi20170525.client import Client as Dypnsapi20170525Client
from alibabacloud_tea_openapi import models as open_api_models
from alibabacloud_dypnsapi20170525 import models as dypnsapi_20170525_models
from alibabacloud_tea_util import models as util_models

from app.core.config import settings


def _build_client() -> Dypnsapi20170525Client:
    config = open_api_models.Config(
        access_key_id=settings.aliyun_access_key_id,
        access_key_secret=settings.aliyun_access_key_secret,
    )
    config.endpoint = "dypnsapi.aliyuncs.com"
    return Dypnsapi20170525Client(config)

def send_sms_code(phone: str, code: str) -> str:
    request = dypnsapi_20170525_models.SendSmsVerifyCodeRequest(
        phone_number=phone,
        sign_name=settings.aliyun_sms_sign_name,
        template_code=settings.aliyun_sms_template_code,
        template_param='{"code":"%s","min":5}' % code,
    )
    response = _build_client().send_sms_verify_code_with_options(
        request, util_models.RuntimeOptions()
    )
    body = response.body
    if body.code != "OK":
        raise RuntimeError(f"{body.code}: {body.message}")
    return body.code