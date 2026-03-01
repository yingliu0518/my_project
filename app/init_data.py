from app.database import async_session_maker, BusinessSceneTemplate


async def init_test_data():
    async with async_session_maker() as session:
        result = await session.execute(
            BusinessSceneTemplate.__table__.select().limit(1)
        )
        if result.fetchone():
            return
        
        test_templates = [
            BusinessSceneTemplate(
                l1_monitor_scene="进度监控",
                l2_follow_up_way="RFX正推跟催",
                l3_extension_definition="MOS活动",
                l4_extension_definition="DN Date,ECRF RAN Remarks,Permit Status",
                follow_up_rule_prompt="满足DN活动不为空,ECRF等于已完成，Permit等于Release，如三个子活动满足，则按跟催模板1发送消息",
                follow_up_template_text_style="标题：您有一个跟催任务，{site_name}站点已具备MOS条件，请开始。内容：{site_name}站点ECRF活动已完成，DN活动已完成，Permit已完成，可以开始MOS活动。",
                follow_up_temlate_prompt="生成MOS活动跟催模板",
                optional_feedback_method="welink,微信,邮件",
                follow_up_setting_frequency="每周一上午",
                follow_up_setting_person="项目PD",
                follow_up_setting_method="welink",
                created_by="system"
            ),
            BusinessSceneTemplate(
                l1_monitor_scene="指标监控",
                l2_follow_up_way="天目标达成",
                l3_extension_definition="勘测活动",
                l4_extension_definition="勘测完成率,勘测及时率",
                follow_up_rule_prompt="勘测完成率低于80%或勘测及时率低于90%时触发跟催",
                follow_up_template_text_style="标题：勘测进度预警。内容：{project_name}项目勘测完成率为{completion_rate}%，请及时跟进。",
                follow_up_temlate_prompt="生成勘测活动跟催模板",
                optional_feedback_method="welink,邮件",
                follow_up_setting_frequency="每日9点",
                follow_up_setting_person="勘测负责人",
                follow_up_setting_method="welink",
                created_by="system"
            ),
            BusinessSceneTemplate(
                l1_monitor_scene="进度监控",
                l2_follow_up_way="周目标达成",
                l3_extension_definition="IC活动",
                l4_extension_definition="IC完成数量,IC合格率",
                follow_up_rule_prompt="IC完成数量未达周目标或IC合格率低于95%时触发跟催",
                follow_up_template_text_style="标题：IC活动周报提醒。内容：本周IC完成{completed_count}个，合格率{qualified_rate}%。",
                follow_up_temlate_prompt="生成IC活动跟催模板",
                optional_feedback_method="welink,微信",
                follow_up_setting_frequency="每周五下午",
                follow_up_setting_person="IC负责人",
                follow_up_setting_method="welink",
                created_by="system"
            )
        ]
        
        session.add_all(test_templates)
        await session.commit()
        print("测试数据初始化完成")
