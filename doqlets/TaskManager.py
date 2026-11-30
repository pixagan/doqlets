# Copyright (c) 2026 Pixagan Technologies Private Limited.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# Created: Anil Variyar


from datetime import datetime
import time


class TaskDB:

    def __init__(self):
        self.db = TaskDB()



class TaskManager:

    def __init__(self):
        self.stack = []
        self.tasks = {}


    async def add_task(self, task_name, task_inputs):

        self.stack.append({
            "task": task_name,
            "inputs": task_inputs,
            "status": "pending",
            "output": None,
            "error": None,
            "timestamp": datetime.now(),
        })



    async def run_task(self, flow, task_inputs):

        start = time.time()
        
        flow_response = flow.run(task_inputs)

        end = time.time()

        workflow_time = end - start

        return flow_response



    