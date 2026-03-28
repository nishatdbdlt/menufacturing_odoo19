# from odoo import http


# class SmartManufacturin(http.Controller):
#     @http.route('/smart__manufacturin/smart__manufacturin', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/smart__manufacturin/smart__manufacturin/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('smart__manufacturin.listing', {
#             'root': '/smart__manufacturin/smart__manufacturin',
#             'objects': http.request.env['smart__manufacturin.smart__manufacturin'].search([]),
#         })

#     @http.route('/smart__manufacturin/smart__manufacturin/objects/<model("smart__manufacturin.smart__manufacturin"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('smart__manufacturin.object', {
#             'object': obj
#         })

