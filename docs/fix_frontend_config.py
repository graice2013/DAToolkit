import os

os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# Fix jsconfig.json
jsconfig_content = '''{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "exclude": ["node_modules", "dist"]
}
'''

with open('jsconfig.json', 'w', encoding='utf-8') as f:
    f.write(jsconfig_content)

print('jsconfig.json fixed!')

# Fix vite.config.js
vite_content = '''import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
'''

with open('vite.config.js', 'w', encoding='utf-8') as f:
    f.write(vite_content)

print('vite.config.js fixed!')
print('Now run: npm run dev')