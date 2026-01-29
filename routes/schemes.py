from flask import render_template, request
from models import Scheme

def schemes_routes(app):
    @app.route("/schemes")
    def schemes():
        category_filter = request.args.get('category')
        
        if category_filter and category_filter != 'All':
            schemes_list = Scheme.query.filter(Scheme.category.ilike(category_filter)).all()
        else:
            schemes_list = Scheme.query.all()
            
        return render_template("schemes.html", schemes=schemes_list)

    @app.route("/schemes/<int:scheme_id>")
    def scheme_detail(scheme_id):
        scheme = Scheme.query.get_or_404(scheme_id)
        return render_template("scheme_detail.html", scheme=scheme)
