import os

os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

content = '''{
  "name": "datamind-frontend",
  "version": "1.0.0",
  "description": "DataMind Intelligent Data Analysis Platform Frontend",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.4.21",
    "element-plus": "^2.6.1",
    "echarts": "^5.5.0",
    "axios": "^1.6.8",
    "pinia": "^2.1.7"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.4",
    "vite": "^5.2.8"
  }
}
'''

with open('package.json', 'w', encoding='utf-8') as f:
    f.write(content)

print('package.json created successfully!')
print('Now run: npm install && npm run dev')