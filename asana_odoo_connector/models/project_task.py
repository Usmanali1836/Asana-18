# -*- coding: utf-8 -*-
###############################################################################
#    Lahore Analytica
###############################################################################
from odoo import fields, models, _
from odoo.exceptions import ValidationError
import logging
import requests

_logger = logging.getLogger(__name__)
try:
    import asana
except ImportError:
    _logger.debug('Cannot `import asana`.')



class ProjectTask(models.Model):
    """
    Inherits the model project.task to add extra fields for the working of
    importing and exporting of the data from odoo to asana
    """
    _inherit = 'project.task'

    asana_ref = fields.Char(string='Asana Reference',
                            help='Asana Reference ID for the project record')

    def action_open_asana(self):
        self.ensure_one()
        if not self.asana_ref:
            return
        return {
            'type': 'ir.actions.act_url',
            'url': f"https://app.asana.com/0/0/{self.asana_ref}",
            'target': 'new',
        }

    def action_push_to_asana(self):
        """
        Method to export the specific task to Asana
        """
        self.ensure_one()
        if self.asana_ref:
            raise ValidationError(_('This task is already linked to Asana.'))
            
        if not self.project_id.asana_ref:
             raise ValidationError(_('The Project is not linked to Asana. Please link the Project first.'))

        configuration = asana.Configuration()
        configuration.access_token = self.env['ir.config_parameter'].sudo().get_param('asana_odoo_connector.asana_app_token')
        api_client = asana.ApiClient(configuration)
        task_instance = asana.TasksApi(api_client)
        workspace_gid = self.env['ir.config_parameter'].sudo().get_param('asana_odoo_connector.asana_workspace_ref')
        
        try:
            body = {
                "data": {
                    'name': self.name,
                    'notes': self.description or '',
                    'due_on': str(self.date_deadline) if self.date_deadline else None,
                    'workspace': workspace_gid,
                    "projects": [self.project_id.asana_ref],
                }
            }
            # Add section membership if stage is mapped
            if self.stage_id.asana_ref:
                body['data']["memberships"] = [{
                     'project': self.project_id.asana_ref,
                     'section': self.stage_id.asana_ref
                }]
                
            response = task_instance.create_task(body, {})
            self.asana_ref = response['gid']
            
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Success'),
                    'message': _('Task pushed to Asana successfully.'),
                    'type': 'success',
                    'sticky': False,
                }
            }
            
        except Exception as exc:
            raise ValidationError(_('Failed to push task to Asana. Check configuration.')) from exc
