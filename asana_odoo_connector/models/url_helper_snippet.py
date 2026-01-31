
    def action_open_asana(self):
        self.ensure_one()
        if not self.asana_ref:
            return
        
        # Base URL for Asana structure: https://app.asana.com/0/{workspace_id}/{project_id or task_id}
        # Ideally we should get the workspace ID but for tasks/projects, the ID alone often works 
        # or we use 0 as a placeholder which Asana redirects.
        
        asana_url = f"https://app.asana.com/0/0/{self.asana_ref}"
        
        return {
            'type': 'ir.actions.act_url',
            'url': asana_url,
            'target': 'new',
        }
