import json
d=json.load(open('channels.json'))
rows=[]
for c in d['categories']:
    n=[x['name'] for x in d['channels'] if x['category']==c['id']]
    rows.append("### %s (%d)\n%s\n\nPlaylist: categories/%s.m3u\n\n%s\n" % (c['title'],len(n),c['description'],c['id'],", ".join(n)))
open('CATEGORIES.md','w').write("# Categories\n\nGenerated from channels.json. Each category is also its own playlist.\n\n"+"\n".join(rows))
print(len(d['channels']))
